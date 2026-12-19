using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Threading;
using System.Windows.Forms;

static class Painel
{
    const int Porta = 8765;
    const string Url = "http://127.0.0.1:8765";
    static string pasta = AppDomain.CurrentDomain.BaseDirectory;
    static Process janela;
    static NotifyIcon bandeja;
    static bool jaFoiAtivo;

    static bool Ativo()
    {
        try { using (TcpClient c = new TcpClient()) { c.Connect("127.0.0.1", Porta); return true; } }
        catch { return false; }
    }

    static bool Iniciar(string exe)
    {
        try
        {
            ProcessStartInfo psi = new ProcessStartInfo(exe, "painel.py");
            psi.WorkingDirectory = pasta;
            psi.UseShellExecute = false;
            psi.CreateNoWindow = true;
            Process.Start(psi);
            return true;
        }
        catch { return false; }
    }

    static string AcharNavegador()
    {
        string pf = Environment.GetEnvironmentVariable("ProgramFiles");
        string pf86 = Environment.GetEnvironmentVariable("ProgramFiles(x86)");
        string local = Environment.GetEnvironmentVariable("LocalAppData");
        string[] caminhos = {
            pf + @"\Google\Chrome\Application\chrome.exe",
            pf86 + @"\Google\Chrome\Application\chrome.exe",
            local + @"\Google\Chrome\Application\chrome.exe",
            pf86 + @"\Microsoft\Edge\Application\msedge.exe",
            pf + @"\Microsoft\Edge\Application\msedge.exe"
        };
        foreach (string c in caminhos)
            if (!string.IsNullOrEmpty(c) && File.Exists(c)) return c;
        return null;
    }

    static void AbrirJanela()
    {
        try
        {
            string nav = AcharNavegador();
            if (nav == null)
            {
                Process.Start(new ProcessStartInfo(Url) { UseShellExecute = true });
                return;
            }
            string args = "--app=" + Url + " --user-data-dir=\"" + Path.Combine(pasta, "perfil")
                + "\" --no-first-run --no-default-browser-check --window-size=1100,880";
            ProcessStartInfo psi = new ProcessStartInfo(nav, args);
            psi.UseShellExecute = false;
            Process p = Process.Start(psi);
            if (janela == null || janela.HasExited) janela = p;
        }
        catch { }
    }

    static void Sair(bool pararServidor)
    {
        if (pararServidor)
        {
            try
            {
                HttpWebRequest r = (HttpWebRequest)WebRequest.Create(Url + "/api/sair");
                r.Timeout = 2000;
                r.GetResponse().Close();
            }
            catch { }
        }
        try { if (janela != null && !janela.HasExited) janela.Kill(); } catch { }
        bandeja.Visible = false;
        Application.Exit();
    }

    static Icon CriarIcone()
    {
        Bitmap bmp = new Bitmap(32, 32);
        using (Graphics g = Graphics.FromImage(bmp))
        {
            g.SmoothingMode = System.Drawing.Drawing2D.SmoothingMode.AntiAlias;
            using (System.Drawing.Drawing2D.LinearGradientBrush br = new System.Drawing.Drawing2D.LinearGradientBrush(
                new Rectangle(0, 0, 32, 32), Color.FromArgb(249, 115, 22), Color.FromArgb(139, 92, 246), 45f))
            {
                g.FillEllipse(br, 1, 1, 30, 30);
            }
            g.FillPolygon(Brushes.White, new Point[] { new Point(12, 9), new Point(12, 23), new Point(24, 16) });
        }
        return Icon.FromHandle(bmp.GetHicon());
    }

    [STAThread]
    static void Main()
    {
        bool novo;
        using (Mutex mx = new Mutex(true, "PainelVideosPixVerse", out novo))
        {
            if (!novo) { AbrirJanela(); return; }
            Application.EnableVisualStyles();

            if (!Ativo())
            {
                if (!Iniciar("pythonw.exe") && !Iniciar("pyw.exe"))
                {
                    MessageBox.Show("Nao encontrei o Python (pythonw). Instale o Python em python.org.", "Painel de Videos", MessageBoxButtons.OK, MessageBoxIcon.Error);
                    return;
                }
                for (int i = 0; i < 50 && !Ativo(); i++) Thread.Sleep(300);
                if (!Ativo())
                {
                    MessageBox.Show("O painel nao iniciou. Abra o PowerShell, entre na pasta PainelVideos e rode: python painel.py (o erro vai aparecer na tela).", "Painel de Videos", MessageBoxButtons.OK, MessageBoxIcon.Error);
                    return;
                }
            }
            jaFoiAtivo = true;

            ContextMenuStrip menu = new ContextMenuStrip();
            menu.Items.Add("Abrir painel", null, (s, e) => AbrirJanela());
            menu.Items.Add("Encerrar", null, (s, e) => Sair(true));
            bandeja = new NotifyIcon();
            bandeja.Icon = CriarIcone();
            bandeja.Text = "Painel de Videos";
            bandeja.ContextMenuStrip = menu;
            bandeja.DoubleClick += (s, e) => AbrirJanela();
            bandeja.Visible = true;

            System.Windows.Forms.Timer relogio = new System.Windows.Forms.Timer();
            relogio.Interval = 5000;
            relogio.Tick += (s, e) =>
            {
                if (Ativo()) jaFoiAtivo = true;
                else if (jaFoiAtivo) Sair(false);
            };
            relogio.Start();

            AbrirJanela();
            Application.Run();
        }
    }
}
