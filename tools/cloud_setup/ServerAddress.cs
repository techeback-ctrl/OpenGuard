using System;
using System.Net;
using System.Net.Sockets;
using System.Runtime.InteropServices;

// Same Windows resolver. Keep the HTTPS Host, SNI and certificate checks on the DNS name.
internal static class ServerAddress {
    [StructLayout(LayoutKind.Sequential)]
    private struct Info {
        internal int flags, family, type, protocol;
        internal UIntPtr length;
        internal IntPtr canonical, address, next;
    }

    [DllImport("ws2_32.dll", CharSet = CharSet.Unicode, ExactSpelling = true)]
    private static extern int GetAddrInfoW(string name, string service, ref Info hints, out IntPtr result);

    [DllImport("ws2_32.dll", ExactSpelling = true)]
    private static extern void FreeAddrInfoW(IntPtr result);

    internal static string Resolve(string name) {
        try {
            Dns.GetHostAddresses(name);
            return name;
        } catch (SocketException ex) {
            if (ex.SocketErrorCode != SocketError.NoRecovery) throw;
        }
        var hints = new Info { family = (int)AddressFamily.InterNetwork, type = (int)SocketType.Stream };
        IntPtr result;
        int error = GetAddrInfoW(name, null, ref hints, out result);
        if (error != 0) throw new SocketException(error);
        if (result == IntPtr.Zero) throw new SocketException((int)SocketError.NoData);
        try {
            var first = (Info)Marshal.PtrToStructure(result, typeof(Info));
            if (first.family != hints.family || first.address == IntPtr.Zero || first.length.ToUInt64() < 16)
                throw new SocketException((int)SocketError.NoData);
            var bytes = new byte[4];
            Marshal.Copy(IntPtr.Add(first.address, 4), bytes, 0, bytes.Length);
            return new IPAddress(bytes).ToString();
        } finally {
            FreeAddrInfoW(result);
        }
    }
}
