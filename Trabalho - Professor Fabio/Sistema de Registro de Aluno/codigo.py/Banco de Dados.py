import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import re

AZUL_PRINCIPAL = "#0A2E73"
AZUL_SECUNDARIO = "#164FB3"
VERDE_DESTAQUE = "#B7E000"
BRANCO = "#FFFFFF"
AZUL_CLARO = "#5CC3E6"

conn = sqlite3.connect("alunos.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS alunos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    matricula TEXT UNIQUE,
    nome TEXT NOT NULL,
    data_nascimento TEXT,
    endereco TEXT,
    telefone TEXT,
    email TEXT UNIQUE,
    curso TEXT,
    foto TEXT
)
""")
conn.commit()

def validar_email(email):
    return re.match(r"[^@]+@[^@]+\.[^@]+", email)

def formatar_data(event):
    texto = entry_data.get().replace("/", "")[:8]
    novo = ""
    if len(texto) >= 2:
        novo += texto[:2] + "/"
    if len(texto) >= 4:
        novo += texto[2:4] + "/"
    if len(texto) > 4:
        novo += texto[4:]
    entry_data.delete(0, tk.END)
    entry_data.insert(0, novo)

def formatar_telefone(event):
    texto = re.sub(r"\D", "", entry_telefone.get())[:11]
    if len(texto) >= 10:
        novo = f"({texto[:2]}) {texto[2:7]}-{texto[7:]}"
    else:
        novo = texto
    entry_telefone.delete(0, tk.END)
    entry_telefone.insert(0, novo)

def mostrar_foto(caminho):
    try:
        img = Image.open(caminho)
        img = img.resize((180, 180))
        img = ImageTk.PhotoImage(img)
        label_foto.config(image=img, text="")
        label_foto.image = img
    except:
        label_foto.config(image="", text="Sem Foto")

def limpar_campos():
    for entry in entries:
        entry.delete(0, tk.END)
    label_foto.config(image="", text="Sem Foto")

def atualizar_tabela():
    for item in tabela.get_children():
        tabela.delete(item)
    cursor.execute("SELECT * FROM alunos")
    for aluno in cursor.fetchall():
        tabela.insert("", "end", values=aluno)

def cadastrar():
    if not entry_nome.get() or not entry_matricula.get():
        messagebox.showwarning("Atenção", "Nome e matrícula são obrigatórios")
        return

    if entry_email.get() and not validar_email(entry_email.get()):
        messagebox.showerror("Erro", "Email inválido")
        return

    try:
        cursor.execute("""
        INSERT INTO alunos (matricula, nome, data_nascimento, endereco, telefone, email, curso, foto)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            entry_matricula.get(),
            entry_nome.get(),
            entry_data.get(),
            entry_endereco.get(),
            entry_telefone.get(),
            entry_email.get(),
            entry_curso.get(),
            entry_foto.get()
        ))
        conn.commit()
        atualizar_tabela()
        limpar_campos()
        messagebox.showinfo("Sucesso", "Aluno cadastrado")
    except sqlite3.IntegrityError:
        messagebox.showerror("Erro", "Matrícula ou email já cadastrados")

def deletar():
    selecionado = tabela.selection()
    if not selecionado:
        return

    if not messagebox.askyesno("Confirmar", "Deseja excluir?"):
        return

    id_aluno = tabela.item(selecionado[0])['values'][0]
    cursor.execute("DELETE FROM alunos WHERE id = ?", (id_aluno,))
    conn.commit()
    atualizar_tabela()

def carregar_dados(event=None):
    selecionado = tabela.selection()
    if not selecionado:
        return

    dados = tabela.item(selecionado[0])['values']
    limpar_campos()

    for i in range(len(entries)):
        entries[i].insert(0, dados[i+1])

    if dados[8]:
        mostrar_foto(dados[8])

def atualizar():
    selecionado = tabela.selection()
    if not selecionado:
        return

    id_aluno = tabela.item(selecionado[0])['values'][0]

    try:
        cursor.execute("""
        UPDATE alunos SET
        matricula=?, nome=?, data_nascimento=?, endereco=?,
        telefone=?, email=?, curso=?, foto=?
        WHERE id=?
        """, (
            entry_matricula.get(),
            entry_nome.get(),
            entry_data.get(),
            entry_endereco.get(),
            entry_telefone.get(),
            entry_email.get(),
            entry_curso.get(),
            entry_foto.get(),
            id_aluno
        ))
        conn.commit()
        atualizar_tabela()
    except sqlite3.IntegrityError:
        messagebox.showerror("Erro", "Duplicado")

def buscar():
    termo = entry_busca.get()
    for item in tabela.get_children():
        tabela.delete(item)

    cursor.execute("""
    SELECT * FROM alunos
    WHERE nome LIKE ? OR matricula LIKE ?
    """, ('%' + termo + '%', '%' + termo + '%'))

    for aluno in cursor.fetchall():
        tabela.insert("", "end", values=aluno)

def mostrar_todos():
    entry_busca.delete(0, tk.END)
    atualizar_tabela()

def selecionar_foto():
    caminho = filedialog.askopenfilename()
    if caminho:
        entry_foto.delete(0, tk.END)
        entry_foto.insert(0, caminho)
        mostrar_foto(caminho)

def fechar():
    conn.close()
    janela.destroy()

janela = tk.Tk()
janela.title("Sistema de Alunos")
janela.geometry("1050x650")
janela.configure(bg=AZUL_SECUNDARIO)

frame_topo = tk.Frame(janela, bg=AZUL_PRINCIPAL, height=80)
frame_topo.pack(fill="x")

tk.Label(frame_topo, text="SISTEMA DE ALUNOS",
         fg=VERDE_DESTAQUE, bg=AZUL_PRINCIPAL,
         font=("Arial", 20, "bold")).pack(pady=10)

frame_principal = tk.Frame(janela, bg=AZUL_SECUNDARIO)
frame_principal.pack(pady=10)

frame_form = tk.Frame(frame_principal, bg=BRANCO, padx=20, pady=15)
frame_form.grid(row=0, column=0, padx=30)

labels = ["Matrícula", "Nome", "Nascimento", "Endereço", "Telefone", "Email", "Curso", "Foto"]
entries = []

for i, texto in enumerate(labels):
    tk.Label(frame_form, text=texto, bg=BRANCO).grid(row=i, column=0, padx=10, pady=6)
    entry = tk.Entry(frame_form, width=35)
    entry.grid(row=i, column=1, padx=10, pady=6)
    entries.append(entry)

entry_matricula, entry_nome, entry_data, entry_endereco, entry_telefone, entry_email, entry_curso, entry_foto = entries

entry_data.bind("<KeyRelease>", formatar_data)
entry_telefone.bind("<KeyRelease>", formatar_telefone)

tk.Button(frame_form,
          text="Selecionar",
          command=selecionar_foto,
          bg="#5CC3E6",
          fg="#FFFFFF",
          width=12,
          font=("Arial", 9, "bold"),
          bd=0,
          cursor="hand2").grid(row=7, column=2, padx=5)

frame_foto = tk.Frame(frame_principal, bg=BRANCO, padx=20, pady=20)
frame_foto.grid(row=0, column=1, padx=30)

label_foto = tk.Label(frame_foto, text="Sem Foto", bg=BRANCO)
label_foto.pack()

frame_botoes = tk.Frame(janela, bg=AZUL_SECUNDARIO)
frame_botoes.pack(pady=20)

def botao(texto, cmd, cor_fundo, cor_texto="#FFFFFF"):
    return tk.Button(
        frame_botoes,
        text=texto,
        command=cmd,
        bg=cor_fundo,
        fg=cor_texto,
        activebackground=cor_fundo,
        activeforeground=cor_texto,
        width=14,
        height=2,
        font=("Arial", 10, "bold"),
        bd=0,
        cursor="hand2"
    )

botao("Cadastrar", cadastrar, "#5CC3E6").grid(row=0, column=0, padx=15)
botao("Atualizar", atualizar, "#B7E000", "#000000").grid(row=0, column=1, padx=15)
botao("Deletar", deletar, "#0A2E73").grid(row=0, column=2, padx=15)
botao("Limpar", limpar_campos, "#6FAFC7").grid(row=0, column=3, padx=15)

frame_busca = tk.Frame(janela, bg=AZUL_SECUNDARIO)
frame_busca.pack(pady=15)

entry_busca = tk.Entry(frame_busca, width=35, font=("Arial", 10))
entry_busca.grid(row=0, column=0, padx=10, ipady=5)

tk.Button(frame_busca, text="Buscar",
          command=buscar,
          bg="#B7E000",
          fg="#000000",
          width=12,
          font=("Arial", 10, "bold"),
          bd=0,
          cursor="hand2").grid(row=0, column=1, padx=10)

tk.Button(frame_busca, text="Mostrar Todos",
          command=mostrar_todos,
          bg="#5CC3E6",
          fg="#FFFFFF",
          width=14,
          font=("Arial", 10, "bold"),
          bd=0,
          cursor="hand2").grid(row=0, column=2, padx=10)

colunas = ("ID", "Matrícula", "Nome", "Nascimento", "Endereço", "Telefone", "Email", "Curso", "Foto")

tabela = ttk.Treeview(janela, columns=colunas, show="headings")

for col in colunas:
    tabela.heading(col, text=col)

tabela.pack(fill="both", expand=True)

tabela.bind("<<TreeviewSelect>>", carregar_dados)

atualizar_tabela()

janela.protocol("WM_DELETE_WINDOW", fechar)
janela.mainloop()