using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Threading;
using System.Windows.Forms;

// Seu Jeito (Painel de Vídeos) — lançador Windows.
// Sobe o servidor local com o Python embutido do próprio pacote,
// aponta o ffmpeg embutido e guarda os dados do usuário fora da
// pasta do programa (%LOCALAPPDATA%\SeuJeito), para desinstalar
// nunca apagar projetos, fotos, clipes ou a chave da pessoa.
static class SeuJeito
{
    static string pasta = AppDomain.CurrentDomain.BaseDirectory;
    static string dados = Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
        "SeuJeito");
    static int Porta = 8765;
    static string Url { get { return "http://127.0.0.1:" + Porta; } }
    static Process janela;
    static NotifyIcon bandeja;
    static bool jaFoiAtivo;

    static bool Ativo()
    {
        try { using (TcpClient c = new TcpClient()) { c.Connect("127.0.0.1", Porta); return true; } }
        catch { return false; }
    }

    static bool IniciarServidor()
    {
        string pythonw = Path.Combine(pasta, "python", "pythonw.exe");
        if (!File.Exists(pythonw)) pythonw = "pythonw.exe";
        try
        {
            ProcessStartInfo psi = new ProcessStartInfo(pythonw, "\"" + Path.Combine(pasta, "app", "painel.py") + "\"");
            psi.WorkingDirectory = Path.Combine(pasta, "app");
            psi.UseShellExecute = false;
            psi.CreateNoWindow = true;
            string ferramentas = Path.Combine(pasta, "ferramentas");
            psi.EnvironmentVariables["PATH"] = ferramentas + ";" + Environment.GetEnvironmentVariable("PATH");
            psi.EnvironmentVariables["SEUJEITO_DADOS"] = dados;
            psi.EnvironmentVariables["SEUJEITO_PORTA"] = Porta.ToString();
            Directory.CreateDirectory(dados);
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

    // Primeira abertura: confere navegador (Chrome/Edge) e as fontes
    // do Windows que o editor oferece. Se faltar algo, avisa em
    // português claro — sem bloquear: OK e o editor abre do mesmo
    // jeito (navegador padrão / fonte padrão). Só avisa uma vez.
    static void ConferirPrimeiraAbertura()
    {
        try
        {
            Directory.CreateDirectory(dados);
            string marca = Path.Combine(dados, ".primeira-abertura-conferida");
            if (File.Exists(marca)) return;

            System.Collections.Generic.List<string> avisos =
                new System.Collections.Generic.List<string>();

            if (AcharNavegador() == null)
                avisos.Add("NAVEGADOR: não achei o Chrome nem o Edge neste PC.\n"
                    + "O Seu Jeito vai abrir no seu navegador padrão — funciona "
                    + "normal, só fica menos parecido com programa.\n"
                    + "Se quiser a janela própria dele, instale o Chrome (ou use "
                    + "o Edge que já vem no Windows), feche e abra de novo.");

            string pastaFontes = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.Windows), "Fonts");
            string[,] fontes = {
                { "Arial", "arial.ttf" }, { "Segoe UI", "segoeui.ttf" },
                { "Verdana", "verdana.ttf" }, { "Tahoma", "tahoma.ttf" },
                { "Calibri", "calibri.ttf" }, { "Georgia", "georgia.ttf" },
                { "Impact", "impact.ttf" }, { "Comic Sans", "comic.ttf" },
                { "Trebuchet", "trebuc.ttf" }, { "Consolas", "consola.ttf" },
                { "Corbel", "corbel.ttf" }, { "Cambria", "cambria.ttc" },
                { "Candara", "candara.ttf" }, { "Book Antiqua", "bookos.ttf" },
                { "Segoe Print", "segoepr.ttf" }, { "Ink Free", "inkfree.ttf" }
            };
            System.Collections.Generic.List<string> faltando =
                new System.Collections.Generic.List<string>();
            for (int i = 0; i < fontes.GetLength(0); i++)
                if (!File.Exists(Path.Combine(pastaFontes, fontes[i, 1])))
                    faltando.Add(fontes[i, 0]);
            if (faltando.Count > 0)
                avisos.Add("FONTES: este PC não tem " + string.Join(", ", faltando.ToArray())
                    + ".\nSem problema: nas legendas e textos o editor usa uma "
                    + "fonte padrão no lugar. Nada quebra, só muda a letra.");

            if (avisos.Count > 0)
                MessageBox.Show(
                    "Só um aviso da primeira abertura (não trava nada):\n\n"
                    + string.Join("\n\n", avisos.ToArray())
                    + "\n\nClique OK que o Seu Jeito abre agora.",
                    "Seu Jeito — primeira abertura",
                    MessageBoxButtons.OK, MessageBoxIcon.Information);

            File.WriteAllText(marca, DateTime.Now.ToString("yyyy-MM-dd HH:mm"));
        }
        catch { }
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
            string perfil = Path.Combine(dados, "perfil");
            Directory.CreateDirectory(perfil);
            string args = "--app=" + Url + " --user-data-dir=\"" + perfil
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
        string ico = Path.Combine(pasta, "SeuJeito.ico");
        try { if (File.Exists(ico)) return new Icon(ico); } catch { }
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
        string portaEnv = Environment.GetEnvironmentVariable("SEUJEITO_PORTA");
        int p;
        if (!string.IsNullOrEmpty(portaEnv) && int.TryParse(portaEnv, out p)) Porta = p;
        bool novo;
        using (Mutex mx = new Mutex(true, "SeuJeitoPainelDeVideos", out novo))
        {
            if (!novo) { AbrirJanela(); return; }
            Application.EnableVisualStyles();
            ConferirPrimeiraAbertura();

            if (!Ativo())
            {
                if (!IniciarServidor())
                {
                    MessageBox.Show("Não consegui iniciar o Seu Jeito. Reinstale o programa ou abra a pasta dele e confira se a pasta python está lá.", "Seu Jeito", MessageBoxButtons.OK, MessageBoxIcon.Error);
                    return;
                }
                for (int i = 0; i < 50 && !Ativo(); i++) Thread.Sleep(300);
                if (!Ativo())
                {
                    MessageBox.Show("O Seu Jeito não iniciou. Feche e abra de novo; se continuar, reinstale por cima (seus projetos ficam guardados).", "Seu Jeito", MessageBoxButtons.OK, MessageBoxIcon.Error);
                    return;
                }
            }
            jaFoiAtivo = true;

            ContextMenuStrip menu = new ContextMenuStrip();
            menu.Items.Add("Abrir o Seu Jeito", null, (s, e) => AbrirJanela());
            menu.Items.Add("Encerrar", null, (s, e) => Sair(true));
            bandeja = new NotifyIcon();
            bandeja.Icon = CriarIcone();
            bandeja.Text = "Seu Jeito — Painel de Vídeos";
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
