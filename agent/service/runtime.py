"""Compose bounded network, retention, report and optional native quota Lab workers."""
import threading
import sqlite3

from agent.service.ipc import ReportPipe
from agent.service.quota_ipc import QuotaPipe
from agent.service.app_picker_ipc import ApplicationPickerPipe
from agent.sync.app_picker import AgentApplicationPicker
from agent.sync.report_source import ChildReportSource
from agent.sync.runtime import AgentSyncRuntime
from agent.time.native_runtime import NativeQuota
from agent.policy.app_controller import AppController,AppOutcome,OwnedApplications
from agent.policy.web_sessions import OwnedWebSessions
from agent.policy.app_rules import AppDecision
from agent.service.block_notices import NoticeStore, app_notice, domain_notice
from agent.sync.activity import ordinary_name


class ServiceRuntime:
    def __init__(self,sync,transport,credentials,pipe,user_sid,session,retention_interval=60,
                 *,quota=None,command_client=None,dns=None,requests_lab=False,application_picker=False,policy_push=None):
        from agent.sync.appeal_identity import RecentBlocks
        self.recent_blocks = RecentBlocks()
        self.credentials = credentials
        source = ChildReportSource(transport,credentials,sync.outbox)
        if requests_lab is True:
            from agent.service.request_ipc import RequestReportPipe
            from agent.sync.request_source import ChildRequestSource
            requests=ChildRequestSource(transport,credentials,sync.outbox,durable=True)
            if quota is not None:
                requests.app_digest = lambda name: self.recent_blocks.lookup(name, self._application_scope())
            if getattr(quota,"activity",None) is not None:
                from agent.service.child_web_ipc import ChildWebReportPipe
                from agent.sync.audit_source import ChildAuditSource
                from agent.sync.child_web_source import ChildWebSource
                self.pipe=ChildWebReportPipe(pipe,user_sid,session,source.read,requests,
                    ChildAuditSource(transport,credentials,sync.outbox),ChildWebSource(transport,credentials))
            else:
                self.pipe=RequestReportPipe(pipe,user_sid,session,source.read,requests)
        else:
            self.pipe=ReportPipe(pipe,user_sid,session,source.read)
        self.notices = NoticeStore()
        self.pipe.read_block_notice = self.read_block_notice
        self.quota, self.command_client, self.policy_push = quota, command_client, policy_push
        self._validate_quota_workers(session, transport)
        journal = quota.runtime.engine.journal if quota is not None else None
        self.sync = AgentSyncRuntime(sync,retention_interval,journal=journal)
        self._quota_channels(pipe, user_sid, session)
        if dns is not None:
            from agent.dns.service import DnsService
            if not isinstance(dns,DnsService) or quota is None or dns.proxy.state!=quota.domain_state:
                raise ValueError("DNS worker requires matching bound quota scope")
        self.dns = dns
        self._configure_managed_targets(quota)
        self.running = threading.Event()
        self._stop = None
        self.app_picker = (ApplicationPickerPipe(
            pipe+"-apps", user_sid, session, AgentApplicationPicker(transport, credentials, self._application_scope))
            if application_picker and quota is not None else None)

    def _quota_channels(self, pipe, user_sid, session):
        # Keep slow policy and calendar reads off the single-client observation pipe.
        self.quota_pipe = self.app_policy_pipe = None
        if self.quota is not None:
            self.quota_pipe = QuotaPipe(pipe+"-quota", user_sid, session, self.quota.observe)
            self.app_policy_pipe = QuotaPipe(pipe+"-app-policy", user_sid, session, None,
                                             self._parent_app_decision, schedule=self._child_schedule)

    def _validate_quota_workers(self, session, transport):
        quota, command, push = self.quota, self.command_client, self.policy_push
        if quota is not None and (not isinstance(quota, NativeQuota) or quota.session != session):
            raise ValueError("explicit bound native quota Lab required")
        if command is not None and (quota is None or command.journal is not quota.runtime.engine.journal):
            raise ValueError("matching quota command journal required")
        if push is not None and (quota is None or push.quota is not quota or push.transport is not transport):
            raise ValueError("matching policy scope and transport required")

    def _configure_managed_targets(self, quota):
        self.app_controller = self.owned_applications = self.owned_web = None
        if quota is not None:
            self.app_controller = AppController(self._app_decision, synthetic=True)
            self.owned_applications = OwnedApplications(self.app_controller, on_outcome=self._record_app_notice)
            self.owned_web = OwnedWebSessions(quota.domain_state)

    def _application_scope(self):
        if self.running.is_set() and self._stop is not None and not self._stop.is_set():
            return self.quota.visible_session_generation()
        return None

    def _child_schedule(self):
        scope = self._application_scope()
        if scope is None or not hasattr(self.quota, "activity_policy"):
            return None
        policy = self.quota.activity_policy()
        if policy and self._application_scope() == scope and self.quota.status()["mode"] == "restricted":
            return policy["schedule"]
        return None

    def _app_decision(self, identity):
        decision = self.quota.application_decision(identity)
        if not self.running.is_set() or self._stop is None or self._stop.is_set():
            return AppDecision("safe_stop", "scope_unavailable")
        return decision

    def _parent_app_decision(self, target):
        scope = self._application_scope() if not isinstance(target, str) else None
        decision = self.quota.parent_application_decision(target)
        if scope is not None and decision.mode == "block" and scope == self._application_scope():
            self.recent_blocks.remember(target, scope)
        if not self.running.is_set() or self._stop is None or self._stop.is_set():
            return AppDecision("safe_stop", "scope_unavailable")
        return decision

    def lab_application_admission(self,identity):
        if not self.running.is_set() or self.app_controller is None:
            return AppOutcome("not_restricted","scope_unavailable")
        quota=self.quota
        with quota.lock:
            producer=getattr(quota,"activity",None)
            context=quota.activity_context() if producer is not None else None
            stamp=producer.outbox.collection_stamp() if context is not None else None
            outcome=self.app_controller.admission(identity)

            def live():
                return (self.running.is_set() and self._stop is not None and not self._stop.is_set()
                        and self.quota is quota and quota.activity is producer)

            if stamp is not None and outcome.state=="launch_denied":
                quota.collect_app_denial(context,stamp[0],identity,outcome.reason,live=live)
            self._record_app_notice(identity,outcome)
            return outcome

    def lab_foreground(self,identity):
        """Explicit owned Lab foreground source; not exposed through IPC or HTTP."""
        if not self.running.is_set() or self.quota is None:
            return
        producer=getattr(self.quota,"activity",None)
        if producer is not None:
            with self.quota.lock:
                policy=self.quota.activity_policy(active=True)
                allowed=identity is not None and self.quota.application_decision(identity).mode=="allow"
                producer.foreground(policy["policy_id"] if policy else None,identity,bool(policy and allowed))

    def lab_dns_query(self,wire,tcp=False):
        """Owned fixture ingress only; no attribution of arbitrary listener clients."""
        if not self.running.is_set() or self.dns is None:
            raise RuntimeError("owned DNS Lab unavailable")
        quota=self.quota
        producer=getattr(quota,"activity",None)
        context=quota.dns_activity_context() if producer is not None else None
        stamp=producer.outbox.collection_stamp() if context is not None else None

        def live():
            return (self.running.is_set() and self._stop is not None and not self._stop.is_set()
                    and self.quota is quota and quota.activity is producer)

        def collect(name,blocked,snapshot):
            if context is None or stamp is None:
                return False
            return quota.collect_dns_activity(context,stamp[0],name,blocked,snapshot,live=live)

        def notify(name,reason,snapshot):
            self._record_dns_notice(name,reason,snapshot)

        return self.dns.proxy.handle(wire,tcp,activity=collect,notice=notify)

    def lab_application_reconcile(self,identity,owned):
        if not self.running.is_set() or self.app_controller is None:
            return AppOutcome("not_restricted","scope_unavailable")
        outcome = self.app_controller.reconcile(identity,owned)
        self._record_app_notice(identity,outcome)
        return outcome

    def _notice_scope(self):
        quota = self.quota
        if (quota is None or not self.running.is_set() or self._stop is None or self._stop.is_set()
                or getattr(quota,"activity",None) is None):
            return None
        context = quota.activity_context()
        stamp = quota.activity.outbox.collection_stamp()
        state = quota.domain_state()
        latest = quota.activity.outbox.collection_stamp()
        if (context is None or stamp is None or latest is None or stamp[0]!=latest[0]
                or state.mode=="safe_stop" or quota.activity_context()!=context):
            return None
        return context, stamp[0], state

    def read_block_notice(self):
        try:
            return self.notices.read(self._notice_scope())
        except (OSError,ValueError,RuntimeError,sqlite3.Error):
            self.notices.clear()
            return None

    def _record_app_notice(self,identity,outcome):
        if not hasattr(self,"notices"):
            return
        try:
            value = app_notice(ordinary_name(identity),outcome)
            if value is not None:
                scope = self._notice_scope()
                if (scope is not None and self.quota.application_decision(identity)==AppDecision("block",outcome.reason)
                        and self._notice_scope()==scope):
                    self.notices.publish(value,scope)
        except (OSError,ValueError,RuntimeError,sqlite3.Error):
            self.notices.clear()

    def _record_dns_notice(self,name,reason,snapshot):
        if not hasattr(self,"notices"):
            return
        try:
            scope = self._notice_scope()
            if scope is not None and scope[2]==snapshot:
                value = domain_notice(name,reason,self.quota.activity.outbox.domains)
                if self._notice_scope()==scope:
                    self.notices.publish(value,scope)
        except (OSError,ValueError,RuntimeError,sqlite3.Error):
            self.notices.clear()

    def lab_watch_application(self, identity, owned):
        """Local, explicit Lab registration; never exposed through remote IPC."""
        if (not self.running.is_set() or self._stop is None or self._stop.is_set()
                or self.owned_applications is None):
            raise RuntimeError("owned application Lab unavailable")
        return self.owned_applications.watch(identity, owned)

    def on_session_event(self,session,event):
        if self.quota is not None:
            self.quota.session_event(session,event)

    def on_power_event(self,event):
        if self.quota is not None:
            self.quota.power_event(event)

    def _run_commands(self,stop):
        result = self.command_client.run(stop,self.credentials,self.quota.command_lease)
        if not stop.is_set():
            self.quota.clear("command_channel_rejected")
            self.quota.runtime.invalidate("command_channel_rejected")
            raise RuntimeError("command worker exited before stop: "+str(result))

    def _workers(self,stop,report_ready):
        jobs = [("report-ipc",lambda:self.pipe.serve(stop,report_ready))]
        events = [report_ready]
        if self.quota is not None:
            jobs.append(("appeal-expiry", lambda: self.recent_blocks.expire(stop)))
            quota_ready, policy_ready = threading.Event(), threading.Event()
            events.extend((quota_ready, policy_ready))
            jobs.extend([("quota-ipc",lambda:self.quota_pipe.serve(stop,quota_ready)),
                         ("app-policy-ipc",lambda:self.app_policy_pipe.serve(stop,policy_ready)),
                         ("quota-sampler",lambda:self.quota.run(stop)),
                         ("quota-sync",lambda:self.quota.sync(stop,self.credentials))])
        if self.owned_applications is not None:
            jobs.append(("owned-applications",lambda:self.owned_applications.run(stop)))
            jobs.append(("owned-web", lambda:self.owned_web.run(stop)))
        if self.command_client is not None:
            jobs.append(("commands",lambda:self._run_commands(stop)))
        if self.policy_push is not None:
            jobs.append(("policy-push",lambda:self.policy_push.run(stop, self.credentials)))
        if self.dns is not None:
            dns_ready = threading.Event()
            jobs.append(("dns",lambda:self.dns.run(stop,dns_ready)))
            events.append(dns_ready)
        if self.app_picker is not None:
            apps_ready = threading.Event()
            jobs.extend([("apps-ipc", lambda: self.app_picker.serve(stop, apps_ready)),
                         ("apps-relay", lambda: self.app_picker.picker.run(stop))])
            events.append(apps_ready)
        return jobs,events

    def run(self,stop,ready):
        self._stop = stop
        report_ready = threading.Event()
        jobs,events = self._workers(stop,report_ready)
        errors,workers = [],[]

        def execute(name,job):
            try:
                job()
            except Exception:
                errors.append(name)
                stop.set()
                for event in events:
                    event.set()

        for name,job in jobs:
            worker = threading.Thread(target=execute,args=(name,job),name="ogk-"+name)
            worker.start()
            workers.append(worker)
        try:
            if not all(event.wait(5) for event in events) or errors or stop.is_set():
                raise RuntimeError("local service listeners unavailable")
            self.running.set()
            ready.set()
            result = self.sync.run(stop,self.credentials)
            if errors:
                raise RuntimeError("agent worker failed: "+",".join(errors))
            return result
        finally:
            self.running.clear()
            self.recent_blocks.clear()
            self.notices.clear()
            stop.set()
            for worker in workers:
                worker.join(15)
            if any(worker.is_alive() for worker in workers):
                raise RuntimeError("agent worker shutdown incomplete")
