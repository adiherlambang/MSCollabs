import tkinter as tk
from apps.resource.services.login_app import LoginApp
from apps.resource.services.main_menu import MainMenuApps

icon_path = './apps/resource/img/logo.ico'

class MainApplication(tk.Tk):
    def __init__(self):
        super().__init__()
        self.login_form = LoginApp(self,title="MSCollabs - Login Apps",icon_path=icon_path,width=450,height=300, on_login_success=self.show_main_menu_apps)
        self.MainMenuApps = MainMenuApps(self,title="MSCollabs - Main Apps",icon_path=icon_path,width=1024,height=600)
        self.resultLogin = {'data': []}
        self.show_login_form()

    def show_login_form(self):
        width,height = 450,300
        self.geometry(f"{width}x{height}")
        self.MainMenuApps.pack_forget()
        self.login_form.pack(expand=True, fill="both")

    def show_main_menu_apps(self, result_login):
        self.geometry("1024x600")
        self.login_form.pack_forget()
        result_login = self.login_form.resultLogin
        credentials = self.login_form.getCredential()
        self.MainMenuApps = MainMenuApps(self, title="MSCollabs - Main Apps", icon_path=icon_path, width=1024, height=600)
        self.MainMenuApps.handle_login_result(result_login)
        self.MainMenuApps.get_credential(credentials)
        self.MainMenuApps.pack(expand=True, fill="both")

    def on_close(self):
        # Add any cleanup or confirmation logic here
        self.destroy()

if __name__ == "__main__":
    app = MainApplication()
    app.mainloop()
