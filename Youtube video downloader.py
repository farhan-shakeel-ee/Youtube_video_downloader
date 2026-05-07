import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
import subprocess
import sys

# Try to import yt-dlp with fallback
try:
    import yt_dlp
    YTDLP_AVAILABLE = True
except ImportError:
    YTDLP_AVAILABLE = False
except Exception as e:
    print(f"Import error: {e}")
    YTDLP_AVAILABLE = False

class YouTubeDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube Downloader")
        self.root.geometry("700x750")
        self.root.resizable(False, False)

        self.download_path = os.path.expanduser("~/Downloads")
        self.is_downloading = False
        self.install_ytdlp_if_needed()
        self.build_ui()

    def install_ytdlp_if_needed(self):
        """Install or fix yt-dlp installation"""
        try:
            # Try to import again
            import yt_dlp
            # Try to get version
            try:
                version = yt_dlp.version.__version__
            except:
                version = "unknown"
            print(f"yt-dlp version: {version}")
            self.ytdlp_available = True
            return
        except Exception as e:
            print(f"Need to install yt-dlp: {e}")
            self.ytdlp_available = False
            
            # Ask user to install
            result = messagebox.askyesno(
                "Install Required Library",
                "yt-dlp is not installed or corrupted.\n\n"
                "Do you want to install it now?\n\n"
                "This will run: pip install yt-dlp"
            )
            
            if result:
                self.install_ytdlp()
            else:
                messagebox.showwarning(
                    "Cannot Continue",
                    "The application cannot work without yt-dlp.\n\n"
                    "Please install it manually:\npip install yt-dlp"
                )

    def install_ytdlp(self):
        """Install yt-dlp"""
        try:
            self.status_label.config(text="Installing yt-dlp...", fg="orange")
            self.root.update()
            
            # Try to install/upgrade yt-dlp
            subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "--force-reinstall", "yt-dlp"])
            
            # Try to import again
            import yt_dlp
            self.ytdlp_available = True
            self.status_label.config(text="yt-dlp installed successfully! Restart the app.", fg="green")
            messagebox.showinfo("Success", "yt-dlp installed!\n\nPlease restart the application.")
            
        except Exception as e:
            self.status_label.config(text="Installation failed", fg="red")
            messagebox.showerror("Error", f"Failed to install yt-dlp:\n\n{str(e)}\n\nPlease install manually:\npip install yt-dlp")

    def build_ui(self):
        # Title
        title = tk.Label(self.root, text="YouTube Downloader", 
                        font=("Arial", 20, "bold"), fg="#e74c3c")
        title.pack(pady=15)

        # URL input
        url_frame = tk.LabelFrame(self.root, text="1. Paste YouTube URL", padx=10, pady=10, font=("Arial", 11, "bold"))
        url_frame.pack(padx=20, pady=10, fill="x")
        
        self.url_entry = tk.Entry(url_frame, width=70, font=("Arial", 11))
        self.url_entry.pack(fill="x", padx=5, pady=5)
        self.url_entry.insert(0, "https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        
        # Buttons frame
        btn_frame = tk.Frame(url_frame)
        btn_frame.pack(fill="x", pady=5)
        
        tk.Button(btn_frame, text="Get Video Info", command=self.get_video_info,
                 bg="#3498db", fg="white", font=("Arial", 10), padx=15).pack(side="left", padx=5)

        # Video info display
        self.info_frame = tk.LabelFrame(self.root, text="Video Information", padx=10, pady=10, font=("Arial", 11, "bold"))
        self.info_frame.pack(padx=20, pady=10, fill="x")
        self.info_label = tk.Label(self.info_frame, text="Click 'Get Video Info' to load video details", 
                                   fg="gray", font=("Arial", 9), wraplength=600, justify="left")
        self.info_label.pack()

        # Format selection
        format_frame = tk.LabelFrame(self.root, text="2. Select Format", padx=10, pady=10, font=("Arial", 11, "bold"))
        format_frame.pack(padx=20, pady=10, fill="x")
        
        self.format_var = tk.StringVar(value="mp4")
        mp4_radio = tk.Radiobutton(format_frame, text="MP4 Video", variable=self.format_var, 
                          value="mp4", command=self.on_format_change, font=("Arial", 10))
        mp4_radio.pack(side="left", padx=20)
        
        mp3_radio = tk.Radiobutton(format_frame, text="MP3 Audio (requires ffmpeg)", variable=self.format_var, 
                          value="mp3", command=self.on_format_change, font=("Arial", 10))
        mp3_radio.pack(side="left", padx=20)

        # Quality selection (for MP4)
        self.quality_frame = tk.LabelFrame(self.root, text="3. Select Quality (MP4 only)", padx=10, pady=10, font=("Arial", 11, "bold"))
        self.quality_frame.pack(padx=20, pady=10, fill="x")
        
        self.quality_var = tk.StringVar(value="best")
        qualities = [("Best Available", "best"), ("720p", "720"), ("480p", "480"), ("360p", "360")]
        for text, val in qualities:
            tk.Radiobutton(self.quality_frame, text=text, variable=self.quality_var, 
                          value=val, font=("Arial", 10)).pack(side="left", padx=15)

        # Save location
        save_frame = tk.LabelFrame(self.root, text="4. Save Location", padx=10, pady=10, font=("Arial", 11, "bold"))
        save_frame.pack(padx=20, pady=10, fill="x")
        
        self.path_label = tk.Label(save_frame, text=self.download_path, fg="#2980b9", 
                                   anchor="w", font=("Arial", 9), wraplength=450)
        self.path_label.pack(side="left", fill="x", expand=True, padx=5)
        
        tk.Button(save_frame, text="Browse", command=self.browse_folder, 
                 bg="#95a5a6", fg="white", padx=15, font=("Arial", 10)).pack(side="right")

        # Progress bar
        self.progress = ttk.Progressbar(self.root, length=620, mode="determinate")
        self.progress.pack(pady=10)

        # Status label
        self.status_label = tk.Label(self.root, text="Ready", fg="#7f8c8d", font=("Arial", 10))
        self.status_label.pack(pady=5)

        # Download button
        self.download_btn = tk.Button(self.root, text="⬇ DOWNLOAD ⬇", command=self.start_download,
                                      bg="#27ae60", fg="white", font=("Arial", 14, "bold"),
                                      padx=40, pady=12, cursor="hand2")
        self.download_btn.pack(pady=15)

        # Tips frame
        tips_frame = tk.LabelFrame(self.root, text="💡 Tips", padx=10, pady=5, font=("Arial", 10, "bold"))
        tips_frame.pack(padx=20, pady=10, fill="x")
        
        tips = [
            "• Always click 'Get Video Info' first to verify the video",
            "• If download fails, update yt-dlp: pip install --upgrade yt-dlp",
            "• MP3 format requires ffmpeg to be installed",
            "• Make sure you have enough disk space"
        ]
        
        for tip in tips:
            tk.Label(tips_frame, text=f"🔹 {tip}", fg="#7f8c8d", font=("Arial", 9), 
                    anchor="w", wraplength=600, justify="left").pack(fill="x", padx=10, pady=3)

    def get_video_info(self):
        """Fetch video information"""
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Missing URL", "Please enter a YouTube URL")
            return
        
        if not self.ytdlp_available:
            messagebox.showerror("Error", "yt-dlp is not installed. Please restart the app.")
            return
        
        self.info_label.config(text="Fetching video info...", fg="orange")
        self.status_label.config(text="Loading video information...", fg="blue")
        self.root.update()
        
        thread = threading.Thread(target=self.fetch_info_thread, args=(url,), daemon=True)
        thread.start()

    def fetch_info_thread(self, url):
        try:
            # Simple options for getting info
            ydl_opts = {
                "quiet": True,
                "no_warnings": True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                title = info.get('title', 'Unknown')
                duration = info.get('duration', 0)
                uploader = info.get('uploader', 'Unknown')
                views = info.get('view_count', 0)
                
                minutes = duration // 60
                seconds = duration % 60
                duration_str = f"{minutes}:{seconds:02d}"
                
                info_text = f"📹 Title: {title}\n👤 Channel: {uploader}\n⏱ Duration: {duration_str}\n👁 Views: {views:,}"
                
                self.root.after(0, lambda: self.info_label.config(text=info_text, fg="#2c3e50"))
                self.root.after(0, lambda: self.status_label.config(text="✅ Video ready! Click DOWNLOAD", fg="green"))
                
        except Exception as e:
            error_msg = str(e)
            self.root.after(0, lambda: self.info_label.config(text=f"❌ Error: {error_msg[:200]}", fg="red"))
            self.root.after(0, lambda: self.status_label.config(text="Error fetching video", fg="red"))

    def on_format_change(self):
        if self.format_var.get() == "mp3":
            self.quality_frame.pack_forget()
        else:
            self.quality_frame.pack(padx=20, pady=10, fill="x")

    def browse_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.download_path = folder
            self.path_label.config(text=folder)

    def progress_hook(self, d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate", 0)
            downloaded = d.get("downloaded_bytes", 0)
            speed = d.get("_speed_str", "")
            
            if total > 0:
                pct = (downloaded / total) * 100
                self.progress["value"] = pct
                speed_text = f" - {speed}" if speed else ""
                self.status_label.config(text=f"Downloading: {pct:.1f}%{speed_text}")
                self.root.update_idletasks()
        elif d["status"] == "finished":
            self.status_label.config(text="Processing file...")
            self.progress["value"] = 100

    def download_video(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Missing URL", "Please enter a YouTube URL")
            self.download_btn.config(state="normal")
            self.is_downloading = False
            return

        fmt = self.format_var.get()
        quality = self.quality_var.get()

        # Basic yt-dlp options that work reliably
        ydl_opts = {
            "outtmpl": os.path.join(self.download_path, "%(title)s.%(ext)s"),
            "progress_hooks": [self.progress_hook],
            "quiet": True,
            "no_warnings": True,
            "ignoreerrors": False,
        }

        # Format selection
        if fmt == "mp3":
            ydl_opts["format"] = "bestaudio/best"
            ydl_opts["postprocessors"] = [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }]
        else:
            # Simple format selection for MP4
            if quality == "best":
                ydl_opts["format"] = "best[ext=mp4]/best"
            else:
                ydl_opts["format"] = f"best[height<={quality}][ext=mp4]/best[height<={quality}]/best"

        try:
            self.root.after(0, lambda: self.status_label.config(text="Starting download...", fg="blue"))
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            self.root.after(0, lambda: self.status_label.config(text="✅ Download complete! ✅", fg="green"))
            self.root.after(0, lambda: messagebox.showinfo("Success", "Video downloaded successfully!"))
            
        except Exception as e:
            error_msg = str(e)
            self.root.after(0, lambda: self.status_label.config(text=f"Error: {error_msg[:80]}", fg="red"))
            self.root.after(0, lambda: messagebox.showerror("Error", f"Download failed:\n\n{error_msg}"))
        finally:
            self.root.after(0, lambda: self.download_btn.config(state="normal"))
            self.is_downloading = False
            self.root.after(0, lambda: self.progress.config(value=0))

    def start_download(self):
        if self.is_downloading:
            return
        
        if not self.ytdlp_available:
            messagebox.showerror("Error", 
                                "yt-dlp is not available.\n\n"
                                "Please restart the app to install it.")
            return
            
        self.is_downloading = True
        self.download_btn.config(state="disabled")
        self.progress["value"] = 0
        thread = threading.Thread(target=self.download_video, daemon=True)
        thread.start()


if __name__ == "__main__":
    root = tk.Tk()
    
    # Fix for high DPI displays
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    
    app = YouTubeDownloader(root)
    root.mainloop()