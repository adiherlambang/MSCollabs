import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from PIL import Image, ImageTk
from time import sleep
from apps.resource.services.auth_service import AuthService
from apps.ms_collabs import MScollabs_apps
import threading

class LoginApp(tk.Frame):
    def __init__(self,master, title, icon_path, width, height, on_login_success):
        super().__init__(master)
        self.master = master
        self.title=title
        self.icon_path = icon_path
        self.width, self.height = width,height
        self.on_login_success = on_login_success
        self.logo_image = None
        self.auth_service = AuthService(master=self)
        self.result_login = None  
        
        self.create_widgets()
    
    def create_widgets(self):
        self.master.title(self.title)
        self.master.iconbitmap(self.icon_path)
        self.master.geometry(f"{self.width}x{self.height}")
        self.ip_var = tk.StringVar()
        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.version_var = tk.StringVar()
        self.server_tree = None
        
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        x = (screen_width - self.width) // 2
        y = (screen_height - self.height) // 2
        
        self.master.geometry(f"+{x}+{y}")
        
        # Create and place a label for the logo/image
        logo_label = ttk.Label(self)
        logo_label.place(relx=0.5, rely=0.2, anchor=tk.CENTER)

        # Replace 'your_image_path.png' with the actual path to your image file
        self.logo_image = tk.PhotoImage(file='./apps/resource/img/msi_logo.png') 
        logo_label.configure(image=self.logo_image)
        logo_label.image = self.logo_image  # Keep a reference to the image

        # Create and place a frame for the login form
        login_frame = ttk.Frame(self, padding=20)
        login_frame.place(relx=0.5, rely=0.6, anchor=tk.CENTER)
        
        cucmVersion_label = ttk.Label(login_frame, text="Call Manager Version :")
        cucmVersion_label.grid(row=0, column=0, padx=10, pady=5, sticky=tk.W)
        cucmVersion_box = ttk.Combobox(login_frame, values=["11.5", "12.5", "14", "15"],state='readonly')
        cucmVersion_box.grid(row=0, column=1, padx=10, pady=5, sticky=tk.EW)
        cucmVersion_box.set("12.5")
        
        cucmVersion_box.bind("<<ComboboxSelected>>", self.on_select)
        
        self.cucmVersion_box = cucmVersion_box
        self.version_var.set("12.5")
        
        # Create and place entry widgets for IP address, username, and password
        ip_label = ttk.Label(login_frame, text="Call Manager IP Address :")
        ip_label.grid(row=1, column=0, padx=10, pady=5, sticky=tk.W)
        ip_entry = ttk.Entry(login_frame,textvariable=self.ip_var)
        ip_entry.insert(0,"198.18.133.3")
        ip_entry.grid(row=1, column=1, padx=10, pady=5, sticky=tk.EW)

        username_label = ttk.Label(login_frame, text="Username :")
        username_label.grid(row=2, column=0, padx=10, pady=5, sticky=tk.W)
        username_entry = ttk.Entry(login_frame,textvariable=self.username_var)
        username_entry.insert(0,"apiuser")
        username_entry.grid(row=2, column=1, padx=10, pady=5, sticky=tk.EW)

        password_label = ttk.Label(login_frame, text="Password :")
        password_label.grid(row=3, column=0, padx=10, pady=5, sticky=tk.W)
        password_entry = ttk.Entry(login_frame, show="*",textvariable=self.password_var)
        password_entry.insert(0,"1234")
        password_entry.grid(row=3, column=1, padx=10, pady=5, sticky=tk.EW)

        # Create and place a login button
        login_button = ttk.Button(login_frame, text="Login", command=self.login,padding=(10, 5))
        login_button.grid(row=5, columnspan=2, pady=10)
        
    def on_select(self,event):
        self.version_var.set(self.cucmVersion_box.get())
        # print(self.version_var)

    def login(self):
        ip = self.ip_var.get()
        username = self.username_var.get()
        password = self.password_var.get()
        version = self.version_var.get()
        
        # print(version)
        
        self.apps = MScollabs_apps(ip=ip, username=username, password=password, version=version)
        self.result_login = self.apps.authenticate()
        
        if self.result_login['responseCode']==0:
            tk.messagebox.showinfo("Login Successful", f"Welcome, {username}")
            self.resultLogin = self.result_login
            self.destroy()  # close the login window
            self.on_login_success(self.result_login)
        elif self.result_login['responseCode']==1:
            tk.messagebox.showerror("Error", self.result_login['data'])
            
    def getCredential(self):
        ip = self.ip_var.get()
        username = self.username_var.get()
        password = self.password_var.get()
        version = self.version_var.get()
        
        credential = {
            "ip":ip,
            "user":username,
            "pass":password,
            'ver':version
        }
        return credential