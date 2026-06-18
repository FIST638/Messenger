import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox, simpledialog
from datetime import datetime
import json

class ChatClientGUI:
    def __init__(self):
        self.client_socket = None
        self.nickname = None
        self.connected = False
        self.current_chat = "Общий чат"
        self.groups = []
        self.users = []
        self.chat_history = {}  # Хранилище истории сообщений для всех чатов
        self.chat_display_cache = {}  # Кэш для отображения чатов
        
        # Фиолетовая тема
        self.colors = {
            'bg': '#1a0b2e',
            'bg_light': '#2d1b4e',
            'fg': '#e8d5ff',
            'entry': '#3d2b5e',
            'button': '#8b5cf6',
            'button_hover': '#a78bfa',
            'own_msg': '#c084fc',
            'other_msg': '#7e22ce',
            'system': '#a855f7',
            'accent': '#f0abfc'
        }
        
        self.window = tk.Tk()
        self.window.title("⚡ FISTOR - Мессенджер")
        self.window.geometry("500x450")
        self.window.configure(bg=self.colors['bg'])
        
        self.show_login()
    
    def show_login(self):
        for widget in self.window.winfo_children():
            widget.destroy()
        
        self.window.geometry("500x550")
        
        logo_frame = tk.Frame(self.window, bg=self.colors['bg'])
        logo_frame.pack(pady=30)
        
        tk.Label(logo_frame, text="⚡", font=('Segoe UI', 60),
                bg=self.colors['bg'], fg=self.colors['button']).pack()
        
        tk.Label(logo_frame, text="FISTOR", 
                font=('Segoe UI', 36, 'bold'),
                bg=self.colors['bg'], fg=self.colors['fg']).pack()
        
        tk.Label(logo_frame, text="Быстрый и безопасный мессенджер", 
                font=('Segoe UI', 10),
                bg=self.colors['bg'], fg=self.colors['system']).pack(pady=5)
        
        card = tk.Frame(self.window, bg=self.colors['bg_light'], relief=tk.RAISED)
        card.pack(pady=20, padx=40, fill=tk.BOTH)
        
        inner = tk.Frame(card, bg=self.colors['bg_light'])
        inner.pack(padx=20, pady=20, fill=tk.BOTH)
        
        tk.Label(inner, text="👤", font=('Segoe UI', 24),
                bg=self.colors['bg_light'], fg=self.colors['accent']).pack()
        
        tk.Label(inner, text="Никнейм", bg=self.colors['bg_light'], 
                fg=self.colors['fg']).pack(anchor=tk.W, pady=(10,0))
        self.nick_entry = tk.Entry(inner, width=30, bg=self.colors['entry'],
                                  fg=self.colors['fg'], font=('Segoe UI', 11),
                                  relief=tk.FLAT)
        self.nick_entry.pack(pady=5, fill=tk.X)
        
        tk.Label(inner, text="Пароль", bg=self.colors['bg_light'], 
                fg=self.colors['fg']).pack(anchor=tk.W, pady=(10,0))
        self.pass_entry = tk.Entry(inner, width=30, bg=self.colors['entry'],
                                  fg=self.colors['fg'], show="•", font=('Segoe UI', 11),
                                  relief=tk.FLAT)
        self.pass_entry.pack(pady=5, fill=tk.X)
        
        tk.Label(inner, text="💡 Новый пользователь будет создан автоматически", 
                bg=self.colors['bg_light'], fg=self.colors['system'],
                font=('Segoe UI', 8)).pack(pady=10)
        
        self.login_btn = tk.Button(inner, text="Войти в FISTOR", command=self.do_login,
                                  bg=self.colors['button'], fg='white',
                                  font=('Segoe UI', 12, 'bold'),
                                  relief=tk.FLAT, cursor='hand2')
        self.login_btn.pack(pady=15, fill=tk.X)
        
        def on_enter(e): self.login_btn.config(bg=self.colors['button_hover'])
        def on_leave(e): self.login_btn.config(bg=self.colors['button'])
        self.login_btn.bind("<Enter>", on_enter)
        self.login_btn.bind("<Leave>", on_leave)
        
        tk.Label(self.window, text="FISTOR v4.0 | © 2024", 
                bg=self.colors['bg'], fg=self.colors['system'],
                font=('Segoe UI', 8)).pack(side=tk.BOTTOM, pady=10)
        
        self.nick_entry.bind('<Return>', lambda e: self.do_login())
        self.pass_entry.bind('<Return>', lambda e: self.do_login())
        self.nick_entry.focus()
    
    def do_login(self):
        nick = self.nick_entry.get().strip()
        pwd = self.pass_entry.get().strip()
        
        if not nick or not pwd:
            messagebox.showerror("Ошибка", "Введите никнейм и пароль!")
            return
        
        self.nickname = nick
        self.login_btn.config(state=tk.DISABLED, text="⏳ Подключение...")
        threading.Thread(target=self.connect_to_server, args=(nick, pwd), daemon=True).start()
    
    def connect_to_server(self, nick, pwd):
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.settimeout(5)
            self.client_socket.connect(('127.0.0.1', 5555))
            self.client_socket.settimeout(None)
            
            self.client_socket.send(f"{nick}:{pwd}".encode('utf-8'))
            response = self.client_socket.recv(4096).decode('utf-8')
            
            if response == "AUTH_SUCCESS":
                self.connected = True
                threading.Thread(target=self.receive_messages, daemon=True).start()
                self.window.after(0, self.show_chat)
            else:
                self.window.after(0, lambda: messagebox.showerror("Ошибка", "Неверный пароль!"))
                self.window.after(0, self.enable_login)
                
        except ConnectionRefusedError:
            self.window.after(0, lambda: messagebox.showerror("Ошибка", "Сервер не запущен!"))
            self.window.after(0, self.enable_login)
        except Exception as e:
            self.window.after(0, lambda: messagebox.showerror("Ошибка", str(e)))
            self.window.after(0, self.enable_login)
    
    def enable_login(self):
        self.login_btn.config(state=tk.NORMAL, text="Войти в FISTOR")
    
    def show_chat(self):
        for widget in self.window.winfo_children():
            widget.destroy()
        
        self.window.geometry("1200x700")
        self.window.title(f"⚡ FISTOR - {self.nickname}")
        
        # Верхняя панель
        toolbar = tk.Frame(self.window, bg=self.colors['bg_light'], height=60)
        toolbar.pack(fill=tk.X)
        
        tk.Label(toolbar, text="⚡ FISTOR", font=('Segoe UI', 18, 'bold'),
                bg=self.colors['bg_light'], fg=self.colors['button']).pack(side=tk.LEFT, padx=15)
        
        tk.Label(toolbar, text=f"👤 {self.nickname}", bg=self.colors['bg_light'],
                fg=self.colors['fg'], font=('Segoe UI', 11)).pack(side=tk.LEFT, padx=20)
        
        btn_frame = tk.Frame(toolbar, bg=self.colors['bg_light'])
        btn_frame.pack(side=tk.RIGHT, padx=10)
        
        tk.Button(btn_frame, text="➕ Создать группу", command=self.create_group,
                 bg=self.colors['button'], fg='white', relief=tk.FLAT).pack(side=tk.LEFT, padx=3)
        tk.Button(btn_frame, text="🔗 Присоединиться", command=self.join_group,
                 bg=self.colors['button'], fg='white', relief=tk.FLAT).pack(side=tk.LEFT, padx=3)
        tk.Button(btn_frame, text="🗑️ Удалить группу", command=self.delete_group,
                 bg='#dc2626', fg='white', relief=tk.FLAT).pack(side=tk.LEFT, padx=3)
        tk.Button(btn_frame, text="🚪 Выйти из группы", command=self.leave_group,
                 bg='#f59e0b', fg='white', relief=tk.FLAT).pack(side=tk.LEFT, padx=3)
        tk.Button(btn_frame, text="❌ Выйти", command=self.disconnect,
                 bg='#dc2626', fg='white', relief=tk.FLAT).pack(side=tk.LEFT, padx=3)
        
        # Основная панель
        main_panel = tk.Frame(self.window, bg=self.colors['bg'])
        main_panel.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # ЛЕВАЯ ПАНЕЛЬ - ЧАТЫ
        left_panel = tk.Frame(main_panel, bg=self.colors['bg_light'])
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 5))
        
        tk.Label(left_panel, text="💬 ЧАТЫ", font=('Segoe UI', 12, 'bold'),
                bg=self.colors['bg_light'], fg=self.colors['accent']).pack(pady=10)
        
        self.chats_listbox = tk.Listbox(left_panel, width=25, height=30,
                                        bg=self.colors['entry'], fg=self.colors['fg'],
                                        selectbackground=self.colors['button'],
                                        font=('Segoe UI', 10), relief=tk.FLAT)
        self.chats_listbox.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        self.chats_listbox.bind('<<ListboxSelect>>', self.on_chat_select)
        
        # ЦЕНТРАЛЬНАЯ ПАНЕЛЬ - ЧАТ
        center_panel = tk.Frame(main_panel, bg=self.colors['bg_light'])
        center_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.chat_title = tk.Label(center_panel, text="Общий чат", 
                                  font=('Segoe UI', 14, 'bold'),
                                  bg=self.colors['bg_light'], fg=self.colors['accent'])
        self.chat_title.pack(pady=10)
        
        self.chat_display = scrolledtext.ScrolledText(center_panel, wrap=tk.WORD,
                                                      bg=self.colors['entry'],
                                                      fg=self.colors['fg'],
                                                      font=('Segoe UI', 10),
                                                      relief=tk.FLAT)
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        self.chat_display.config(state=tk.DISABLED)
        
        # Панель ввода
        input_frame = tk.Frame(center_panel, bg=self.colors['bg_light'])
        input_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        self.message_entry = tk.Entry(input_frame, bg=self.colors['entry'],
                                      fg=self.colors['fg'], font=('Segoe UI', 11),
                                      relief=tk.FLAT)
        self.message_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.message_entry.bind('<Return>', lambda e: self.send_message())
        
        tk.Button(input_frame, text="Отправить", command=self.send_message,
                 bg=self.colors['button'], fg='white', relief=tk.FLAT,
                 padx=20).pack(side=tk.RIGHT)
        
        # ПРАВАЯ ПАНЕЛЬ - ПОЛЬЗОВАТЕЛИ
        right_panel = tk.Frame(main_panel, bg=self.colors['bg_light'])
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(5, 0))
        
        tk.Label(right_panel, text="👥 ПОЛЬЗОВАТЕЛИ", font=('Segoe UI', 12, 'bold'),
                bg=self.colors['bg_light'], fg=self.colors['accent']).pack(pady=10)
        
        self.users_listbox = tk.Listbox(right_panel, width=25, height=30,
                                        bg=self.colors['entry'], fg=self.colors['fg'],
                                        font=('Segoe UI', 10), relief=tk.FLAT)
        self.users_listbox.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        
        # Запрашиваем группы и историю
        self.window.after(500, self.request_groups)
        self.message_entry.focus()
    
    def display_chat(self, chat_name):
        """Отображает чат из сохраненной истории"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete(1.0, tk.END)
        
        if chat_name in self.chat_history and self.chat_history[chat_name]:
            for msg in self.chat_history[chat_name]:
                self.chat_display.insert(tk.END, msg)
        else:
            # Если нет истории, просто показываем пустой чат (без надписи)
            pass
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def request_groups(self):
        if self.connected:
            try:
                self.client_socket.send(b"GET_GROUPS:")
            except:
                pass
    
    def receive_messages(self):
        while self.connected:
            try:
                data = self.client_socket.recv(65536).decode('utf-8')
                if not data:
                    break
                
                print(f"📥 Получено: {data[:80]}")
                
                if data.startswith("USERS:"):
                    users = data[6:].split(',') if data[6:] else []
                    self.window.after(0, self.update_users, users)
                
                elif data.startswith("MYGROUPS:"):
                    groups = json.loads(data[9:])
                    self.groups = groups
                    self.window.after(0, self.update_chats)
                
                elif data.startswith("HISTORY:"):
                    history = json.loads(data[8:])
                    for chat_name, messages in history.items():
                        # Сохраняем историю в форматированном виде
                        if chat_name not in self.chat_history:
                            self.chat_history[chat_name] = []
                        for msg in messages:
                            time = datetime.strptime(msg["timestamp"], "%Y-%m-%d %H:%M:%S").strftime("%H:%M")
                            formatted = f"[{time}] {msg['sender']}: {msg['message']}\n"
                            self.chat_history[chat_name].append(formatted)
                        
                        # Если это текущий чат - отображаем
                        if chat_name == self.current_chat:
                            self.window.after(0, self.display_chat, chat_name)
                
                elif data.startswith("GROUP_MSG:"):
                    parts = data[10:].split(":", 1)
                    if len(parts) == 2:
                        group, msg = parts
                        time = datetime.now().strftime("%H:%M")
                        formatted = f"[{time}] {msg}\n"
                        
                        # Сохраняем в историю
                        if group not in self.chat_history:
                            self.chat_history[group] = []
                        self.chat_history[group].append(formatted)
                        
                        # Если это текущий чат - отображаем
                        if self.current_chat == group:
                            self.window.after(0, self.add_message_to_display, msg)
                        else:
                            self.window.after(0, self.highlight_group, group)
                
                elif data.startswith("MSG:"):
                    msg = data[4:]
                    time = datetime.now().strftime("%H:%M")
                    formatted = f"[{time}] {msg}\n"
                    
                    # Сохраняем в историю
                    if "Общий чат" not in self.chat_history:
                        self.chat_history["Общий чат"] = []
                    self.chat_history["Общий чат"].append(formatted)
                    
                    # Если это текущий чат - отображаем
                    if self.current_chat == "Общий чат":
                        self.window.after(0, self.add_message_to_display, msg)
                
                elif data.startswith("SUCCESS:"):
                    msg = data[8:]
                    self.window.after(0, lambda m=msg: messagebox.showinfo("Успех", m))
                    self.window.after(500, self.request_groups)
                
                elif data.startswith("ERROR:"):
                    msg = data[6:]
                    self.window.after(0, lambda m=msg: messagebox.showerror("Ошибка", m))
                
            except Exception as e:
                print(f"Ошибка: {e}")
                break
        
        self.connected = False
    
    def add_message_to_display(self, message):
        """Добавляет сообщение в отображение чата"""
        self.chat_display.config(state=tk.NORMAL)
        time = datetime.now().strftime("%H:%M")
        
        if message.startswith("[SYSTEM]") or message.startswith("[ОФЛАЙН]"):
            self.chat_display.insert(tk.END, f"[{time}] {message}\n", "system")
            self.chat_display.tag_config("system", foreground=self.colors['system'])
        elif ":" in message:
            name = message.split(":", 1)[0]
            text = message.split(":", 1)[1]
            
            if name == self.nickname:
                self.chat_display.insert(tk.END, f"[{time}] {name}: {text}\n", "own")
                self.chat_display.tag_config("own", foreground=self.colors['own_msg'])
            else:
                self.chat_display.insert(tk.END, f"[{time}] {name}: {text}\n", "other")
                self.chat_display.tag_config("other", foreground=self.colors['other_msg'])
        else:
            self.chat_display.insert(tk.END, f"[{time}] {message}\n")
        
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def update_users(self, users):
        self.users_listbox.delete(0, tk.END)
        for user in users:
            if user == self.nickname:
                self.users_listbox.insert(tk.END, f"⭐ {user} (Вы)")
            elif user:
                self.users_listbox.insert(tk.END, f"👤 {user}")
    
    def update_chats(self):
        current_selection = self.chats_listbox.curselection()
        current_chat_name = None
        if current_selection:
            current_chat_name = self.chats_listbox.get(current_selection[0])
        
        self.chats_listbox.delete(0, tk.END)
        self.chats_listbox.insert(0, "🌐 Общий чат")
        for group in self.groups:
            if group != "Общий чат":
                self.chats_listbox.insert(tk.END, f"👥 {group}")
        
        # Восстанавливаем выделение
        if current_chat_name:
            for i in range(self.chats_listbox.size()):
                if self.chats_listbox.get(i) == current_chat_name:
                    self.chats_listbox.selection_set(i)
                    break
        else:
            self.chats_listbox.selection_set(0)
    
    def on_chat_select(self, event):
        selection = self.chats_listbox.curselection()
        if selection:
            chat = self.chats_listbox.get(selection[0])
            
            # Сохраняем текущий чат
            if chat.startswith("🌐"):
                self.current_chat = "Общий чат"
                self.chat_title.config(text="Общий чат")
            elif chat.startswith("👥"):
                self.current_chat = chat[2:]
                self.chat_title.config(text=f"Группа: {self.current_chat}")
            
            # Отображаем сохраненную историю чата
            self.display_chat(self.current_chat)
    
    def highlight_group(self, group_name):
        for i in range(self.chats_listbox.size()):
            chat = self.chats_listbox.get(i)
            if chat == f"👥 {group_name}":
                self.chats_listbox.itemconfig(i, fg='#FFD700')
                break
    
    def send_message(self):
        message = self.message_entry.get().strip()
        if not message or not self.connected:
            return
        
        try:
            if self.current_chat == "Общий чат":
                self.client_socket.send(f"MSG:{message}".encode('utf-8'))
                # Добавляем сообщение сразу в отображение и историю
                time = datetime.now().strftime("%H:%M")
                formatted = f"[{time}] {self.nickname}: {message}\n"
                if "Общий чат" not in self.chat_history:
                    self.chat_history["Общий чат"] = []
                self.chat_history["Общий чат"].append(formatted)
                self.add_message_to_display(f"{self.nickname}: {message}")
            else:
                self.client_socket.send(f"GROUP_MSG:{self.current_chat}:{message}".encode('utf-8'))
                time = datetime.now().strftime("%H:%M")
                formatted = f"[{time}] {self.nickname}: {message}\n"
                if self.current_chat not in self.chat_history:
                    self.chat_history[self.current_chat] = []
                self.chat_history[self.current_chat].append(formatted)
                self.add_message_to_display(f"{self.nickname}: {message}")
            
            self.message_entry.delete(0, tk.END)
        except:
            pass
    
    def create_group(self):
        name = simpledialog.askstring("Создать группу", "Введите название группы:")
        if name:
            self.client_socket.send(f"CREATE_GROUP:{name}:None".encode('utf-8'))
    
    def join_group(self):
        name = simpledialog.askstring("Присоединиться к группе", "Введите название группы:")
        if name:
            self.client_socket.send(f"JOIN_GROUP:{name}:None".encode('utf-8'))
    
    def delete_group(self):
        if not self.groups:
            messagebox.showinfo("Нет групп", "У вас нет групп для удаления!")
            return
        
        name = simpledialog.askstring("Удалить группу", 
                                      f"Ваши группы: {', '.join(self.groups)}\n\n"
                                      f"Введите название группы для удаления (только если вы создатель):")
        if name and name in self.groups:
            if name == "Общий чат":
                messagebox.showerror("Ошибка", "Нельзя удалить Общий чат!")
                return
            
            result = messagebox.askyesno("Подтверждение", 
                                        f"Вы уверены, что хотите удалить группу '{name}'?\n"
                                        f"Это действие нельзя отменить!")
            if result:
                self.client_socket.send(f"DELETE_GROUP:{name}".encode('utf-8'))
    
    def leave_group(self):
        if not self.groups:
            messagebox.showinfo("Нет групп", "У вас нет групп для выхода!")
            return
        
        name = simpledialog.askstring("Выйти из группы", 
                                      f"Ваши группы: {', '.join(self.groups)}\n\n"
                                      f"Введите название группы для выхода:")
        if name and name in self.groups:
            if name == "Общий чат":
                messagebox.showerror("Ошибка", "Нельзя выйти из Общего чата!")
                return
            
            result = messagebox.askyesno("Подтверждение", 
                                        f"Вы уверены, что хотите выйти из группы '{name}'?")
            if result:
                self.client_socket.send(f"LEAVE_GROUP:{name}".encode('utf-8'))
    
    def disconnect(self):
        self.connected = False
        if self.client_socket:
            try:
                self.client_socket.close()
            except:
                pass
        self.window.quit()
    
    def run(self):
        self.window.protocol("WM_DELETE_WINDOW", self.disconnect)
        self.window.mainloop()

if __name__ == "__main__":
    app = ChatClientGUI()
    app.run()