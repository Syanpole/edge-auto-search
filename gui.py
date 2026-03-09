"""
GUI Application for Microsoft Edge Auto Search
Provides a visual interface to start/stop search sessions
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import json
from pathlib import Path
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from auto_search import EdgeAutoSearch


class AutoSearchGUI:
    """GUI for controlling the auto search system"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Microsoft Edge Auto Search")
        self.root.geometry("600x500")
        self.root.resizable(True, True)
        
        # Set icon color scheme
        self.root.configure(bg="#1e1e1e")
        
        # Initialize auto search
        self.auto_search = None
        self.search_thread = None
        self.load_config()
        
        # Create UI
        self.create_widgets()
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
    
    def load_config(self):
        """Load configuration and initialize auto search"""
        try:
            self.auto_search = EdgeAutoSearch()
            self.accounts = self.auto_search.get_accounts()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load config: {e}")
            self.accounts = []
    
    def create_widgets(self):
        """Create all GUI widgets"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure styles
        style.configure("TFrame", background="#1e1e1e")
        style.configure("TLabel", background="#1e1e1e", foreground="#ffffff", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10), padding=10)
        style.configure("Header.TLabel", font=("Segoe UI", 16, "bold"), foreground="#00a8ff")
        style.configure("Status.TLabel", font=("Segoe UI", 11), foreground="#00ff00")
        style.configure("TCombobox", font=("Segoe UI", 10))
        style.configure("TProgressbar", thickness=20)
        
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header_label = ttk.Label(main_frame, text="Edge Auto Search", style="Header.TLabel")
        header_label.pack(pady=(0, 20))
        
        # Account selection frame
        account_frame = ttk.Frame(main_frame)
        account_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(account_frame, text="Select Account:").pack(side=tk.LEFT, padx=(0, 10))
        
        self.account_var = tk.StringVar()
        account_names = [acc.get("name", f"Account {i}") for i, acc in enumerate(self.accounts)]
        self.account_combo = ttk.Combobox(account_frame, textvariable=self.account_var, 
                                          values=account_names, state="readonly", width=30)
        self.account_combo.pack(side=tk.LEFT)
        if account_names:
            self.account_combo.current(0)
        
        # Schedule info
        self.schedule_label = ttk.Label(account_frame, text="")
        self.schedule_label.pack(side=tk.LEFT, padx=(15, 0))
        self.account_combo.bind("<<ComboboxSelected>>", self.update_schedule_info)
        self.update_schedule_info()
        
        # Progress frame
        progress_frame = ttk.Frame(main_frame)
        progress_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(progress_frame, text="Progress:").pack(anchor=tk.W)
        
        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, 
                                             maximum=100, mode='determinate')
        self.progress_bar.pack(fill=tk.X, pady=(5, 0))
        
        self.progress_label = ttk.Label(progress_frame, text="0/0 searches")
        self.progress_label.pack(anchor=tk.E, pady=(5, 0))
        
        # Control buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))

        self.start_button = tk.Button(button_frame, text="▶  START", command=self.start_search,
                                       bg="#00a86b", fg="white", font=("Segoe UI", 12, "bold"),
                                       width=15, height=2, cursor="hand2")
        self.start_button.pack(side=tk.LEFT, padx=(0, 10))

        self.stop_button = tk.Button(button_frame, text="■  STOP", command=self.stop_search,
                                      bg="#dc3545", fg="white", font=("Segoe UI", 12, "bold"),
                                      width=15, height=2, cursor="hand2", state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT)

        # Mobile mode checkbox
        mode_frame = ttk.Frame(main_frame)
        mode_frame.pack(fill=tk.X, pady=(0, 10))

        self.mobile_var = tk.BooleanVar(value=False)
        self.mobile_check = tk.Checkbutton(
            mode_frame, text="📱  Mobile Mode (simulate phone — earns separate mobile points)",
            variable=self.mobile_var,
            bg="#1e1e1e", fg="#ffffff", selectcolor="#333333",
            activebackground="#1e1e1e", activeforeground="#ffffff",
            font=("Segoe UI", 10), cursor="hand2"
        )
        self.mobile_check.pack(anchor=tk.W)
        
        # Status frame
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(status_frame, text="Status:").pack(anchor=tk.W)
        self.status_label = ttk.Label(status_frame, text="Ready", style="Status.TLabel")
        self.status_label.pack(anchor=tk.W)
        
        # Log frame
        log_frame = ttk.Frame(main_frame)
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(log_frame, text="Log:").pack(anchor=tk.W)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=12, 
                                                   bg="#2d2d2d", fg="#ffffff",
                                                   font=("Consolas", 9),
                                                   insertbackground="white")
        self.log_text.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        
        # Footer
        footer_frame = ttk.Frame(main_frame)
        footer_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Label(footer_frame, text="Schedule: Account 1 (12AM-2AM) | Account 2 (3AM-5AM)",
                  font=("Segoe UI", 8)).pack(side=tk.LEFT)
    
    def update_schedule_info(self, event=None):
        """Update schedule info label based on selected account"""
        idx = self.account_combo.current()
        if idx >= 0 and idx < len(self.accounts):
            schedule = self.accounts[idx].get("schedule", {})
            start = schedule.get("start_hour", 0)
            end = schedule.get("end_hour", 24)
            self.schedule_label.config(text=f"(Scheduled: {start}:00 - {end}:00)")
    
    def log(self, message):
        """Add message to log"""
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
    
    def update_status(self, message):
        """Update status from search thread (thread-safe)"""
        def update():
            self.status_label.config(text=message)
            self.log(message)
            
            # Update progress
            if self.auto_search:
                current = self.auto_search.current_search
                total = self.auto_search.total_searches
                if total > 0:
                    progress = (current / total) * 100
                    self.progress_var.set(progress)
                    self.progress_label.config(text=f"{current}/{total} searches")
        
        self.root.after(0, update)
    
    def start_search(self):
        """Start the search session"""
        idx = self.account_combo.current()
        if idx < 0:
            messagebox.showwarning("Warning", "Please select an account")
            return
        
        # Disable start button, enable stop
        self.start_button.config(state=tk.DISABLED, bg="#666666")
        self.stop_button.config(state=tk.NORMAL, bg="#dc3545")
        self.account_combo.config(state=tk.DISABLED)
        self.mobile_check.config(state=tk.DISABLED)

        # Reset progress
        self.progress_var.set(0)
        self.progress_label.config(text="0/0 searches")

        # Clear log
        self.log_text.delete(1.0, tk.END)

        # Reload config in case it was changed
        self.auto_search.reload_config()
        self.accounts = self.auto_search.get_accounts()

        is_mobile = self.mobile_var.get()
        mode_tag = "📱 MOBILE" if is_mobile else "🖥️ PC"
        self.log(f"Mode: {mode_tag}")

        # Start search in thread
        self.search_thread = threading.Thread(target=self.run_search, args=(idx, is_mobile), daemon=True)
        self.search_thread.start()
    
    def run_search(self, account_index, mobile=False):
        """Run search in background thread"""
        try:
            self.auto_search.run_for_account(account_index, callback=self.update_status, mobile=mobile)
        except Exception as e:
            self.update_status(f"Error: {e}")
        finally:
            self.root.after(0, self.search_complete)
    
    def search_complete(self):
        """Called when search completes"""
        self.start_button.config(state=tk.NORMAL, bg="#00a86b")
        self.stop_button.config(state=tk.DISABLED, bg="#666666")
        self.account_combo.config(state="readonly")
        self.mobile_check.config(state=tk.NORMAL)
        self.status_label.config(text="Complete")
    
    def stop_search(self):
        """Stop the current search session"""
        if self.auto_search:
            self.auto_search.stop()
            self.status_label.config(text="Stopping...")
            self.log("Stop requested - waiting for current search to finish...")
    
    def on_close(self):
        """Handle window close"""
        if self.auto_search and self.auto_search.is_running:
            if messagebox.askyesno("Confirm Exit", "Search is in progress. Stop and exit?"):
                self.auto_search.stop()
                self.root.after(1000, self.root.destroy)
        else:
            self.root.destroy()


def main():
    """Main entry point"""
    root = tk.Tk()
    app = AutoSearchGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
