import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk, ImageSequence
from apps.resource.services.auth_service import AuthService
from apps.ms_collabs import MScollabs_apps
import threading
import time

class LoadingScreen(tk.Toplevel):
    def __init__(self, master, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.title("Loading...")
        self.resizable(False, False)

        # Remove window border and buttons
        self.overrideredirect(True)
        self.configure(bg="white")

        # Load the animated GIF
        gif_path = "./apps/resource/img/loading.gif"  # Replace with the actual path to your GIF
        gif = Image.open(gif_path)
        self.frames = [ImageTk.PhotoImage(frame) for frame in ImageSequence.Iterator(gif)]
        self.index = 0

        self.label = ttk.Label(self, text="Please Wait...", image=self.frames[0], compound="top")
        self.label.pack(padx=5, pady=5)
        

        # Center the loading window on the screen
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = 80
        window_height = 80
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        self.grab_set()

        # Start the animation
        self.animate_flag = True
        self.after(40, self.animate)

    def animate(self):
        if self.animate_flag:
        # Update the image to the next frame
            self.index = (self.index + 1) % len(self.frames)
            self.label.configure(image=self.frames[self.index])
            self.after(40, self.animate)
            
    def stop_animation(self):
        self.animate_flag = False

class MainMenuApps(tk.Frame):
    def __init__(self, master, title, icon_path, width, height):
        super().__init__(master)
        self.master = master
        self.title=title
        self.icon_path = icon_path
        self.width, self.height = width, height
        self.credential = None
        self.auth_service = AuthService(master=self)
        self.loading_screen = None
        self.create_widgets()

    def create_widgets(self):
        self.master.title(self.title)
        self.master.iconbitmap(self.icon_path)
        self.master.geometry(f"{self.width}x{self.height}")
        
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
         # Calculate the x and y coordinates to center the window
        x = (screen_width - self.width) // 2
        y = (screen_height - self.height) // 2
        
        self.master.geometry(f"+{x}+{y}")
        
        # Configure the weight to allocate more space to the sidebar
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=3)
        style = ttk.Style()
        
        notebook = ttk.Notebook(self)
        notebook.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        #Createtabs
        dashboard_tab = ttk.Frame(notebook)
        phone_tab = ttk.Frame(notebook)
        
        phone_tab.grid_rowconfigure(1, weight=1)
        phone_tab.grid_columnconfigure(2, weight=1)
        
        #Addtabs
        notebook.add(dashboard_tab, text="Dashboard")
        notebook.add(phone_tab, text="Inventory Device")
        
        dashboard_tab.bind("<Configure>", self.on_dashboard_tab_configure)
        phone_tab.bind("<Configure>", self.on_phone_tab_configure)
        
        # Create a separate sidebar for each tab
        dashboard_sidebar = ttk.Frame(dashboard_tab, padding="20")
        dashboard_sidebar.pack(side=tk.LEFT, fill="both", expand=False)
        
        phone_sidebar = ttk.Frame(phone_tab, padding="20")
        phone_sidebar.pack(side=tk.LEFT, fill="both", expand=False)       

        # Add a custom separator between the sidebar and content
        separator = tk.Canvas(dashboard_tab, width=5, bg="#d9d9d9", highlightthickness=0)
        separator.pack(side=tk.LEFT, fill='y', padx=10)

        style.map("Modern.TButton",
                  foreground=[('active', '#4CAF50'), ('pressed', '#4CAF50')],
                  background=[('active', 'white'), ('pressed', '#d9d9d9')])
        
        sync_img = Image.open('./apps/resource/img/sync.png')
        btn_sync_img = ImageTk.PhotoImage(sync_img)
        
        self.btn_sync_img = btn_sync_img
        # ip, username, password = self.login_form.get_credentials()

        sync_button = ttk.Button(dashboard_sidebar, image=self.btn_sync_img, compound='top', text="Sync", command="", style="Modern.TButton")
        sync_button.grid(row=0, columnspan=2, pady=10)
        
        server_list_frame = ttk.Frame(dashboard_tab)
        server_list_frame.pack(side=tk.LEFT, fill="both", expand=True)

        server_list_label = ttk.Label(server_list_frame, text="Call Manager Cluster:")
        server_list_label.grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)

        server_tree = ttk.Treeview(server_list_frame, columns=("Servers","Role","usage"), show="headings", height=5)
        server_tree.heading("Servers", text="Server")
        server_tree.heading("Role", text="Node")
        server_tree.heading("usage", text="Usage")
        
        # Create a vertical scrollbar for the treeview
        scrollbar = ttk.Scrollbar(server_list_frame, orient="vertical", command=server_tree.yview)
        server_tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack the treeview and scrollbar
        server_tree.grid(row=1, column=0, padx=10, pady=5, sticky=tk.EW)
        scrollbar.grid(row=1, column=1, sticky="ns")
        
        # Set the server_tree attribute in the LoginApp instance
        self.server_tree = server_tree
        
        phone_table_frame = ttk.Frame(phone_tab)
        phone_table_frame.pack(side=tk.LEFT, fill="both", expand=True)
        
        phone_table_label_container = ttk.Frame(phone_table_frame)
        phone_table_label_container.pack(side=tk.TOP, fill="x",pady=10, expand=False)
        
        self.phoneTableindex = tk.IntVar()
        
        phone_table_label = ttk.Label(phone_table_label_container, text="Total Device in the list : ")
        phone_table_label.pack(side=tk.LEFT)
        
        phone_table_index_label = ttk.Label(phone_table_label_container, textvariable=self.phoneTableindex)
        phone_table_index_label.pack(side=tk.LEFT)
        
        # search_frame = ttk.Frame(phone_table_frame)
        # search_frame.pack(side=tk.TOP, fill="x", pady=5)
        
        # self.search_var = tk.StringVar()
        # search_entry = tk.Entry(search_frame, textvariable=self.search_var)
        # search_entry.pack(side=tk.LEFT, fill="x", expand=False)
        
        # search_btn = tk.Button(search_frame, text="Search", command=self.search)
        # search_btn.pack(side=tk.LEFT, padx=5)
        
        # # Reset button
        # reset_btn = tk.Button(search_frame, text="Reset", command=self.reset)
        # reset_btn.pack(side=tk.LEFT, padx=5)
        
        style.map("Treeview",
                  background=[('selected', '#4CAF50')],  # Change '#4CAF50' to the desired background color
                  foreground=[('selected', 'white')])   # Change 'white' to the desired text color

        phone_table = ttk.Treeview(phone_table_frame, columns=("Name", "Model", "Status", "IPAdress", "Extension", "DevicePool", "CSS", "SerialNumber"), show="headings", height=5)

        # Define a default width
        default_width = 100

        # Configure columns
        columns = ["Name", "Model", "Status", "IPAdress", "Extension", "DevicePool", "CSS", "SerialNumber"]
        for col in columns:
            phone_table.column(col, width=default_width, stretch=tk.YES)
            phone_table.heading(col, text=col)
        
        
        vertical_scrollbar = ttk.Scrollbar(phone_table_frame, orient="vertical", command=phone_table.yview)
        vertical_scrollbar.pack(side=tk.RIGHT, fill="y")
        phone_table.configure(yscrollcommand=vertical_scrollbar.set)

        phone_table.pack(side=tk.LEFT, fill="both", expand=True)
        self.phone_table = phone_table
        
        self.phone_table.bind("<Control-c>", self.on_treeview_click)
        
        phone_img = Image.open('./apps/resource/img/phone.png')
        btn_phone_img = ImageTk.PhotoImage(phone_img)
        
        self.btn_phone_img = btn_phone_img
        
        find_button = ttk.Button(phone_sidebar,image=self.btn_phone_img, compound="top", text="Get Phone", command=self.get_inventory_phone_async)
        find_button.pack(pady=10)
        
        # tes_button = ttk.Button(phone_sidebar, text="tes", command=self.perfmon_openSession)
        # tes_button.pack(pady=20)
        
    def search(self):
        query = self.search_var.get().lower()
        print("Searching for:", query)  # Debug print

        for item in self.phone_table.get_children():
            item_values = " ".join(self.phone_table.item(item, 'values')).lower()
            print("Item:", item, "Values:", item_values)  # Debug print

            if query in item_values:
                print("Match found for item:", item)  # Debug print
                self.phone_table.reattach(item, '', 'end')
            else:
                print("No match for item:", item)  # Debug print
                self.phone_table.detach(item)


    def reset(self):
        self.search_var.set("")
        for item in self.phone_table.get_children():
            self.phone_table.item(item, tags='')  # Reset any tags if set
            self.phone_table.item(item, open=True)

        
    def on_treeview_click(self, event):
        # Identify the region where the click occurred
        region = self.phone_table.identify("region", event.x, event.y)
        if region == "cell":
            row_id = self.phone_table.identify_row(event.y)
            col_id = self.phone_table.identify_column(event.x)
            if row_id and col_id:
                # Extracting the column index from the column id
                col_index = int(col_id.replace('#', '')) - 1
                # Getting the value from the selected cell
                cell_value = self.phone_table.item(row_id, 'values')[col_index]
                # Copying to clipboard
                self.master.clipboard_clear()
                self.master.clipboard_append(cell_value)
                tk.messagebox.showinfo("Info",f"Copied '{cell_value}' to clipboard.")
                # print(f"Copied '{cell_value}' from column {col_id} to clipboard.")
        
        
    def on_dashboard_tab_configure(self, event):
        # This function will be called when the dashboard_tab is configured
        if self.server_tree is not None:
            for item in self.server_tree.get_children():
                self.server_tree.delete(item)

        if hasattr(self, 'result_login') and 'data' in self.result_login:
            # print(self.result_login)
            print(self.result_login)
            for data_item in self.result_login['data']['return']['processNode']:
                name = getattr(data_item, 'name', 'Unknown')
                node = getattr(data_item, 'processNodeRole', 'Unknown')
                usage = getattr(data_item, 'nodeUsage', 'Unknown')
                if name == "EnterpriseWideData":
                    pass
                else:
                    self.server_tree.insert("", "end", values=(name,node,usage))
                
    def on_phone_tab_configure(self, event):
        pass
            
    def handle_login_result(self, result_login):
        self.result_login = result_login
        
        
    def get_credential(self,credential):
        self.credential = credential
        
    def get_inventory_phone_async(self):
        self.loading_screen = LoadingScreen(self.master)
        # Create a new thread for the get_inventory_phone method
        thread = threading.Thread(target=self.get_inventory_phone, daemon=True)
        thread.start()
        
    def get_inventory_phone(self):
        ip = self.credential['ip']
        username = self.credential['user']
        password = self.credential['pass']
        version = self.credential['ver']
        
        for item in self.phone_table.get_children():
            self.phone_table.delete(item)

        self.app = MScollabs_apps(ip, username, password, version)
        result = self.app.getInventoryPhone()
        
        if result['responseCode'] == 0:
            data = result['data']
            
            for index,row_data in enumerate(data):
                # print(index)
                values = (
                    row_data.get('name',''),
                    row_data.get('model',''),
                    row_data.get('status',''),
                    row_data.get('ip',''),
                    row_data.get('extension',''),
                    row_data.get('dp',''),
                    row_data.get('css',''),
                )
                self.phone_table.insert("","end",iid=index ,values=values, tags='data')
                self.phoneTableindex.set(value=len(data))
            # print("Inventory Data:", data)
        else:
            tk.messagebox.showerror("Error", result['data'])

        time.sleep(1)
        self.loading_screen.stop_animation()
        self.loading_screen.after(0, self.loading_screen.destroy)
        
    def perfmon_listCounter(self):
        ip = self.credential['ip']
        username = self.credential['user']
        password = self.credential['pass']
        
        result = self.auth_service.listCounterData(ip, username, password)
        if result['responseCode'] == 0:
            counterName = result['data']
            for name in counterName:
                if name['Name']['_value_1']=='Cisco CallManager':
                    print(name['ArrayOfCounter'])
        else:
            error_message = result['data']
            print("Error:", error_message)
            
    def perfmon_openSession(self):
        ip = self.credential['ip']
        username = self.credential['user']
        password = self.credential['pass']
        
        result = self.auth_service.perfmon_openSession(ip, username, password)
        if result['responseCode'] == 0:
            print(result)
        else:
            error_message = result['data']
            print("Error:", error_message)