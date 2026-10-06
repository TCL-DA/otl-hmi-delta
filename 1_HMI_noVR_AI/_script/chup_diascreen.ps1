Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices; using System.Drawing;
public class C4 {
 [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f);
 [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y);
 [DllImport("user32.dll")] public static extern void mouse_event(uint f,uint x,uint y,uint d,int e);
 [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L,T,R,B; }
 public static void Dbl(int x,int y){ SetCursorPos(x,y); System.Threading.Thread.Sleep(250);
   mouse_event(2,0,0,0,0); mouse_event(4,0,0,0,0); System.Threading.Thread.Sleep(90);
   mouse_event(2,0,0,0,0); mouse_event(4,0,0,0,0); }
 public static Bitmap Shot(IntPtr h){ RECT r; GetWindowRect(h,out r);
   Bitmap b=new Bitmap(r.R-r.L,r.B-r.T);
   using(Graphics g=Graphics.FromImage(b)){ IntPtr hdc=g.GetHdc(); PrintWindow(h,hdc,2); g.ReleaseHdc(hdc);} return b; }
}
"@ -ReferencedAssemblies System.Drawing
$p = Get-Process -Name DIAScreen -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $p) { "DIAScreen khong chay"; exit }
"tieu de: $($p.MainWindowTitle)"
[void][C4]::SetForegroundWindow($p.MainWindowHandle)
Start-Sleep -Milliseconds 900
[C4]::Dbl(350, 825)
Start-Sleep -Seconds 6
$out = $args[0]
$b = [C4]::Shot($p.MainWindowHandle); $b.Save($out,[System.Drawing.Imaging.ImageFormat]::Png); $b.Dispose()
"anh: $out"
