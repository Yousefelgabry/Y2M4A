import yt_dlp
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
import threading
import math

class GradientFrame(tk.Canvas):
    def __init__(self, parent, color1="#667eea", color2="#764ba2", **kwargs):
        super().__init__(parent, **kwargs, highlightthickness=0, bd=0)
        self.color1 = color1
        self.color2 = color2
        self.bind("<Configure>", self._draw_gradient)
        
    def _draw_gradient(self, event=None):
        self.delete("gradient")
        width = self.winfo_width()
        height = self.winfo_height()
        
        if width < 1 or height < 1:
            return
            
        limit = width
        
        r1, g1, b1 = self.winfo_rgb(self.color1)
        r2, g2, b2 = self.winfo_rgb(self.color2)
        r_ratio = (r2 - r1) / limit
        g_ratio = (g2 - g1) / limit
        b_ratio = (b2 - b1) / limit

        for i in range(limit):
            nr = int(r1 + (r_ratio * i))
            ng = int(g1 + (g_ratio * i))
            nb = int(b1 + (b_ratio * i))
            color = f'#{nr//256:02x}{ng//256:02x}{nb//256:02x}'
            self.create_line(i, 0, i, height, fill=color, tags="gradient")

class ModernCard(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg="#1a1d29", **kwargs)
        self.configure(highlightbackground="#2d3142", highlightthickness=1)

class AnimatedButton(tk.Canvas):
    def __init__(self, parent, text, command, **kwargs):
        super().__init__(parent, height=56, bg="#1a1d29", highlightthickness=0, **kwargs)
        self.command = command
        self.text = text
        self.is_enabled = True
        self.hover = False
        
        # Gradient colors
        self.gradient_stops = ["#667eea", "#764ba2", "#f093fb", "#667eea"]
        self.current_offset = 0
        
        self.bg_rect = self.create_rectangle(4, 4, 0, 52, fill="#667eea", outline="", width=0, tags="btn")
        self.create_rectangle(0, 0, 0, 56, fill="", outline="#667eea", width=2, tags="border")
        self.text_item = self.create_text(0, 28, text=text, fill="white", 
                                         font=("Segoe UI", 13, "bold"), tags="btn")
        
        self.bind("<Button-1>", self.on_click)
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Configure>", self.on_resize)
        
    def on_resize(self, event):
        self.coords(self.bg_rect, 4, 4, event.width-4, event.height-4)
        self.coords("border", 0, 0, event.width, event.height)
        self.coords(self.text_item, event.width/2, event.height/2)
        
    def on_click(self, event):
        if self.is_enabled and self.command:
            self.animate_click()
            self.command()
            
    def animate_click(self):
        self.itemconfig(self.bg_rect, fill="#5568d3")
        self.after(100, lambda: self.itemconfig(self.bg_rect, fill="#667eea"))
            
    def on_enter(self, event):
        if self.is_enabled:
            self.hover = True
            self.animate_gradient()
            
    def on_leave(self, event):
        self.hover = False
        
    def animate_gradient(self):
        if self.hover and self.is_enabled:
            colors = ["#667eea", "#764ba2", "#f093fb"]
            idx = (self.current_offset // 10) % len(colors)
            self.itemconfig(self.bg_rect, fill=colors[idx])
            self.current_offset += 1
            self.after(50, self.animate_gradient)
            
    def set_enabled(self, enabled):
        self.is_enabled = enabled
        color = "#667eea" if enabled else "#4a4e69"
        self.itemconfig(self.bg_rect, fill=color)
        self.itemconfig("border", outline=color)

class CircularProgress(tk.Canvas):
    def __init__(self, parent, size=60, **kwargs):
        super().__init__(parent, width=size, height=size, bg="#1a1d29", highlightthickness=0, **kwargs)
        self.size = size
        self.angle = 0
        self.is_animating = False
        
        # Background circle
        self.create_oval(5, 5, size-5, size-5, outline="#2d3142", width=4)
        
        # Progress arc
        self.arc = self.create_arc(5, 5, size-5, size-5, 
                                   start=90, extent=0, 
                                   outline="#667eea", width=4, style="arc")
        
    def start(self):
        self.is_animating = True
        self.animate()
        
    def stop(self):
        self.is_animating = False
        self.itemconfig(self.arc, extent=0)
        
    def animate(self):
        if self.is_animating:
            self.angle = (self.angle + 10) % 360
            extent = 120 + 120 * math.sin(math.radians(self.angle * 2))
            start = self.angle
            self.itemconfig(self.arc, start=start, extent=extent)
            self.after(30, self.animate)

class YouTubeDownloaderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube Audio Downloader")
        self.root.geometry("800x700")
        self.root.minsize(1200, 1200)  # Minimum size
        self.root.resizable(True, True)  # Allow resizing
        self.root.configure(bg="#0d1117")
        
        self.output_path = tk.StringVar(value=str(Path.home() / "Downloads"))
        self.is_downloading = False
        
        self.create_widgets()
        
    def create_widgets(self):
        # Main container
        main_frame = tk.Frame(self.root, bg="#0d1117")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        # Gradient header
        header = GradientFrame(main_frame, color1="#667eea", color2="#764ba2", height=200, bg="#667eea")
        header.pack(fill=tk.BOTH, padx=0, pady=0, side=tk.TOP)
        
        # Logo/Icon (centered dynamically)
        self.header = header
        header.create_text(0, 90, text="YouTube Audio Downloader", 
                          font=("Segoe UI", 26, "bold"), fill="white", tags="title")
        header.create_text(0, 130, text="Premium quality audio with embedded artwork", 
                          font=("Segoe UI", 11), fill="#e0e7ff", tags="subtitle")
        
        header.bind("<Configure>", self._center_header_text)
        
        # Content area
        content = tk.Frame(main_frame, bg="#0d1117")
        content.pack(fill=tk.BOTH, expand=True, padx=40, pady=30, side=tk.TOP)
        
        # URL Card
        url_card = ModernCard(content)
        url_card.pack(fill=tk.X, pady=(0, 20))
        
        url_inner = tk.Frame(url_card, bg="#1a1d29")
        url_inner.pack(fill=tk.BOTH, padx=25, pady=20)
        
        tk.Label(url_inner, text="Video URL", 
                font=("Segoe UI", 11, "bold"), 
                bg="#1a1d29", fg="#e0e7ff").pack(anchor=tk.W, pady=(0, 10))
        
        url_frame = tk.Frame(url_inner, bg="#2d3142", highlightbackground="#667eea", highlightthickness=2)
        url_frame.pack(fill=tk.X)
        
        self.url_entry = tk.Entry(url_frame, 
                                  font=("Segoe UI", 12), 
                                  bg="#2d3142", 
                                  fg="#ffffff",
                                  insertbackground="#667eea",
                                  relief=tk.FLAT,
                                  bd=0)
        self.url_entry.pack(fill=tk.BOTH, padx=15, pady=12)
        
        # Settings Card
        settings_card = ModernCard(content)
        settings_card.pack(fill=tk.X, pady=(0, 20))
        
        settings_inner = tk.Frame(settings_card, bg="#1a1d29")
        settings_inner.pack(fill=tk.BOTH, padx=25, pady=20)
        
        tk.Label(settings_inner, text="Download Settings", 
                font=("Segoe UI", 11, "bold"), 
                bg="#1a1d29", fg="#e0e7ff").pack(anchor=tk.W, pady=(0, 15))
        
        # Folder selection
        folder_frame = tk.Frame(settings_inner, bg="#1a1d29")
        folder_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(folder_frame, text="Save Location", 
                font=("Segoe UI", 9), 
                bg="#1a1d29", fg="#9ca3af").pack(anchor=tk.W, pady=(0, 8))
        
        folder_input = tk.Frame(folder_frame, bg="#2d3142", highlightbackground="#667eea", highlightthickness=1)
        folder_input.pack(fill=tk.X)
        
        self.folder_entry = tk.Entry(folder_input, 
                                     textvariable=self.output_path,
                                     font=("Segoe UI", 10), 
                                     bg="#2d3142", 
                                     fg="#d1d5db",
                                     relief=tk.FLAT,
                                     state="readonly",
                                     bd=0,
                                     readonlybackground="#2d3142")
        self.folder_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=12, pady=10)
        
        browse = tk.Button(folder_input, text="Browse", 
                          command=self.browse_folder,
                          bg="#667eea", fg="white",
                          font=("Segoe UI", 10),
                          relief=tk.FLAT, bd=0,
                          padx=15, cursor="hand2",
                          activebackground="#5568d3")
        browse.pack(side=tk.RIGHT, padx=3, pady=3)
        
        # Playlist option
        self.playlist_var = tk.BooleanVar(value=False)
        playlist_frame = tk.Frame(settings_inner, bg="#0f1419", highlightbackground="#667eea", highlightthickness=1)
        playlist_frame.pack(fill=tk.X, pady=(0, 15))
        
        playlist_check = tk.Checkbutton(playlist_frame,
                                       text="Download entire playlist/mix (up to 50 videos)",
                                       variable=self.playlist_var,
                                       font=("Segoe UI", 10, "bold"),
                                       bg="#0f1419", fg="#e0e7ff",
                                       selectcolor="#2d3142",
                                       activebackground="#0f1419",
                                       activeforeground="#ffffff",
                                       cursor="hand2", bd=0)
        playlist_check.pack(anchor=tk.W, padx=15, pady=12)
        
        # Quality selection
        tk.Label(settings_inner, text="Audio Quality", 
                font=("Segoe UI", 9), 
                bg="#1a1d29", fg="#9ca3af").pack(anchor=tk.W, pady=(0, 8))
        
        self.quality_var = tk.StringVar(value="192")
        quality_frame = tk.Frame(settings_inner, bg="#1a1d29")
        quality_frame.pack(fill=tk.X)
        
        for val, label in [("192", "High Quality\n192 kbps"), 
                           ("128", "Medium Quality\n128 kbps"), 
                           ("96", "Low Quality\n96 kbps")]:
            rb_frame = tk.Frame(quality_frame, bg="#2d3142", highlightbackground="#667eea", highlightthickness=1)
            rb_frame.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=(0, 10) if val != "96" else 0)
            
            rb = tk.Radiobutton(rb_frame,
                               text=f"{label}",
                               variable=self.quality_var,
                               value=val,
                               font=("Segoe UI", 9, "bold"),
                               bg="#2d3142", fg="#d1d5db",
                               selectcolor="#667eea",
                               activebackground="#2d3142",
                               activeforeground="#ffffff",
                               cursor="hand2", bd=0,
                               indicatoron=0,
                               padx=10, pady=12)
            rb.pack(fill=tk.BOTH, expand=True)
        
        # Status area
        status_card = ModernCard(content)
        status_card.pack(fill=tk.X, pady=(0, 20))
        
        status_inner = tk.Frame(status_card, bg="#1a1d29")
        status_inner.pack(fill=tk.BOTH, padx=25, pady=20)
        
        status_top = tk.Frame(status_inner, bg="#1a1d29")
        status_top.pack(fill=tk.X)
        
        self.progress_circle = CircularProgress(status_top, size=50)
        self.progress_circle.pack(side=tk.LEFT, padx=(0, 15))
        
        status_text_frame = tk.Frame(status_top, bg="#1a1d29")
        status_text_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        tk.Label(status_text_frame, text="Status", 
                font=("Segoe UI", 9), 
                bg="#1a1d29", fg="#9ca3af").pack(anchor=tk.W)
        
        self.status_label = tk.Label(status_text_frame, 
                                     text="Ready to download", 
                                     font=("Segoe UI", 11, "bold"), 
                                     bg="#1a1d29", fg="#e0e7ff",
                                     anchor=tk.W)
        self.status_label.pack(anchor=tk.W, fill=tk.X)
        
        # Download button
        button_container = tk.Frame(content, bg="#0d1117")
        button_container.pack(fill=tk.X, pady=(10, 0))
        
        self.download_btn = AnimatedButton(button_container, 
                                          "Start Download", 
                                          self.start_download)
        self.download_btn.pack(fill=tk.X, expand=True)
        
    def _center_header_text(self, event):
        """Center header text when window resizes"""
        width = event.width
        self.header.coords("title", width/2, 90)
        self.header.coords("subtitle", width/2, 130)
    
    def browse_folder(self):
        folder = filedialog.askdirectory(initialdir=self.output_path.get())
        if folder:
            self.output_path.set(folder)
    
    def update_status(self, message, color="#e0e7ff"):
        self.status_label.config(text=message, fg=color)
        self.root.update_idletasks()
    
    def progress_hook(self, d):
        if d['status'] == 'downloading':
            percent = d.get('_percent_str', 'N/A')
            speed = d.get('_speed_str', 'N/A')
            filename = d.get('filename', '')
            if filename:
                import os
                filename = os.path.basename(filename)
                self.update_status(f"{filename[:35]}... {percent} • {speed}", "#a5b4fc")
            else:
                self.update_status(f"Downloading {percent} • {speed}", "#a5b4fc")
        elif d['status'] == 'finished':
            self.update_status("Converting to M4A with artwork...", "#c4b5fd")
    
    def download_audio(self, url, output_path, quality, is_playlist):
        try:
            Path(output_path).mkdir(exist_ok=True)
            
            self.update_status("Initializing download...", "#a5b4fc")
            
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': f'{output_path}/%(title)s.%(ext)s',
                'postprocessors': [
                    {'key': 'FFmpegExtractAudio', 'preferredcodec': 'm4a', 'preferredquality': quality},
                    {'key': 'FFmpegMetadata', 'add_metadata': True},
                    {'key': 'EmbedThumbnail', 'already_have_thumbnail': False},
                ],
                'writethumbnail': True,
                'postprocessor_args': ['-c:a', 'aac'],
                'progress_hooks': [self.progress_hook],
                'quiet': True,
                'no_warnings': True,
                'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
                'fragment_retries': 10,
                'retries': 10,
                'skip_unavailable_fragments': True,
                'ignoreerrors': True,
                'nocheckcertificate': True,
                'noplaylist': not is_playlist,
                'lazy_playlist': True,
                'playlistend': 50 if is_playlist else 1,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                self.update_status("Downloading...", "#a5b4fc")
                ydl.download([url])
                
                self.progress_circle.stop()
                self.update_status("Download completed successfully!", "#86efac")
                messagebox.showinfo("Success", "Download completed successfully!")
            
        except Exception as e:
            self.progress_circle.stop()
            self.update_status(f"Error: {str(e)}", "#fca5a5")
            messagebox.showerror("Error", f"Download failed:\n\n{str(e)}")
        
        finally:
            self.is_downloading = False
            self.download_btn.set_enabled(True)
    
    def start_download(self):
        url = self.url_entry.get().strip()
        
        if not url:
            messagebox.showwarning("Warning", "Please enter a YouTube URL")
            return
        
        if self.is_downloading:
            return
        
        self.is_downloading = True
        self.download_btn.set_enabled(False)
        self.progress_circle.start()
        self.update_status("Starting download...", "#a5b4fc")
        
        thread = threading.Thread(
            target=self.download_audio,
            args=(url, self.output_path.get(), self.quality_var.get(), self.playlist_var.get()),
            daemon=True
        )
        thread.start()

def main():
    root = tk.Tk()
    app = YouTubeDownloaderGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()