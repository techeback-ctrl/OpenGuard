// One bounded message between Edge and the installed Standard User UI runtime.
using System;
using System.Diagnostics;
using System.IO;
using System.Text;

internal static class OpenGuardEdge {
    const string Origin = "chrome-extension://cmamjkpkhhicikcmjfkbnmodlplgfnce/";

    static byte[] Read(Stream source, int max) {
        using (var reader = new BinaryReader(source, Encoding.UTF8, true)) {
            int length = reader.ReadInt32();
            if (length < 1 || length > max) throw new InvalidDataException();
            var bytes = reader.ReadBytes(length);
            if (bytes.Length != length) throw new EndOfStreamException();
            return bytes;
        }
    }

    static void Write(Stream target, byte[] bytes) {
        using (var writer = new BinaryWriter(target, Encoding.UTF8, true)) {
            writer.Write(bytes.Length);
            writer.Write(bytes);
            writer.Flush();
        }
    }

    static byte[] Response(byte[] message) {
        var local = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
        string view = Path.Combine(local, "OpenGuardKidsCloudLab", "View");
        string exe = Path.Combine(view, "Scripts", "python.exe");
        var start = new ProcessStartInfo(exe, "-I -B -m agent.tray.web_host " + Origin) {
            WorkingDirectory = view,
            UseShellExecute = false,
            CreateNoWindow = true,
            RedirectStandardInput = true,
            RedirectStandardOutput = true,
            RedirectStandardError = true
        };
        using (var child = Process.Start(start)) {
            child.BeginErrorReadLine();
            Write(child.StandardInput.BaseStream, message);
            child.StandardInput.Close();
            // The one response is much smaller than the pipe buffer.
            if (!child.WaitForExit(25000)) {
                child.Kill();
                throw new TimeoutException();
            }
            if (child.ExitCode != 0) throw new IOException();
            return Read(child.StandardOutput.BaseStream, 128);
        }
    }

    static int Main(string[] args) {
        if (args.Length < 1 || args[0] != Origin) return 2;
        try {
            var data = Read(Console.OpenStandardInput(), 64);
            Write(Console.OpenStandardOutput(), Response(data));
            return 0;
        } catch {
            return 1;
        }
    }
}
