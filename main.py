# -*- coding: utf-8 -*-
import customtkinter as ctk
from tkinter import messagebox
import database as db
import requests

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sistema Escolar v7.0")
        self.geometry("900x900")
        self.id_aluno_editando = None
        self.id_prof_editando = None
        db.criar_tabelas()
        self.tela_login()

    def limpar_tela(self):
        for widget in self.winfo_children(): widget.destroy()

    def buscar_cep(self):
        cep = self.ent_end.get().replace("-", "").strip()
        if len(cep) == 8:
            try:
                r = requests.get(f"https://viacep.com.br/ws/{cep}/json/")
                d = r.json()
                if "erro" not in d:
                    self.ent_end.delete(0, 'end')
                    self.ent_end.insert(0, f"{d['logradouro']}, {d['bairro']}, {d['localidade']}-{d['uf']}")
                else: messagebox.showwarning("CEP", "CEP nao encontrado.")
            except: messagebox.showerror("Erro", "Falha na conexao.")

    def tela_login(self):
        self.limpar_tela()
        ctk.CTkLabel(self, text="SISTEMA ESCOLAR", font=("Roboto", 24, "bold")).pack(pady=40)
        self.user = ctk.CTkEntry(self, placeholder_text="Usuario", width=300); self.user.pack(pady=10)
        self.pw = ctk.CTkEntry(self, placeholder_text="Senha", width=300, show="*"); self.pw.pack(pady=10)
        ctk.CTkButton(self, text="ENTRAR", width=300, command=self.validar).pack(pady=20)

    def validar(self):
        if db.verificar_login(self.user.get(), self.pw.get()): self.menu()
        else: messagebox.showerror("Erro", "Login Invalido")

    def menu(self):
        self.limpar_tela()
        self.id_aluno_editando = None
        self.id_prof_editando = None
        ctk.CTkLabel(self, text="MENU PRINCIPAL", font=("Roboto", 26, "bold")).pack(pady=40)
        ctk.CTkButton(self, text="GERENCIAR ALUNOS", width=400, height=50, command=self.tela_alunos).pack(pady=10)
        ctk.CTkButton(self, text="GERENCIAR PROFESSORES", width=400, height=50, fg_color="#2b719e", command=self.tela_professores).pack(pady=10)
        
        # --- NOVO BOTÃO ADICIONADO ---
        ctk.CTkButton(self, text="RELATÓRIO GERAL", width=400, height=50, fg_color="#555555", command=self.tela_relatorio).pack(pady=10)
        
        ctk.CTkButton(self, text="SAIR / LOGOUT", fg_color="red", width=400, command=self.tela_login).pack(pady=30)

    # --- FUNÇÃO DA NOVA TELA DE RELATÓRIO ---
    def tela_relatorio(self):
        self.limpar_tela()
        ctk.CTkLabel(self, text="RELATÓRIO GERAL DE AULAS", font=("Roboto", 20, "bold")).pack(pady=10)
        
        self.grid_r = ctk.CTkTextbox(self, width=850, height=500, font=("Consolas", 11))
        self.grid_r.pack(pady=10)
        
        header = f"{'ALUNO':<25} | {'CURSO':<15} | {'DIA':<10} | {'HORA':<10} | {'PROFESSOR':<20}\n"
        self.grid_r.insert("end", header + "-"*85 + "\n")
        
        try:
            dados = db.relatorio_geral_db()
            for r in dados:
                linha = f"{r[0]:<25} | {r[1]:<15} | {r[2]:<10} | {r[3]:<10} | {r[4]:<20}\n"
                self.grid_r.insert("end", linha)
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao buscar dados: {e}")

        ctk.CTkButton(self, text="VOLTAR AO MENU", fg_color="gray", width=200, command=self.menu).pack(pady=10)

    # --- MÉTODOS ORIGINAIS (ALUNOS) ---
    def tela_alunos(self):
        self.limpar_tela()
        ctk.CTkLabel(self, text="GESTÃO DE ALUNOS", font=("Roboto", 20)).pack(pady=10)
        self.ent_nome = ctk.CTkEntry(self, placeholder_text="Nome Completo", width=500); self.ent_nome.pack(pady=5)
        self.ent_curso = ctk.CTkEntry(self, placeholder_text="Curso", width=500); self.ent_curso.pack(pady=5)
        f_cep = ctk.CTkFrame(self, fg_color="transparent"); f_cep.pack(pady=5)
        self.ent_end = ctk.CTkEntry(f_cep, placeholder_text="CEP para buscar", width=390); self.ent_end.pack(side="left", padx=5)
        ctk.CTkButton(f_cep, text="Buscar CEP", width=100, command=self.buscar_cep).pack(side="left")
        self.ent_mail = ctk.CTkEntry(self, placeholder_text="E-mail", width=500); self.ent_mail.pack(pady=5)
        self.ent_tel = ctk.CTkEntry(self, placeholder_text="Telefone", width=500); self.ent_tel.pack(pady=5)
        self.ent_p_id = ctk.CTkEntry(self, placeholder_text="ID do Professor", width=500); self.ent_p_id.pack(pady=5)
        btns = ctk.CTkFrame(self, fg_color="transparent"); btns.pack(pady=10)
        ctk.CTkButton(btns, text="Salvar", fg_color="green", width=110, command=self.salvar_a).pack(side="left", padx=2)
        ctk.CTkButton(btns, text="Editar", fg_color="orange", text_color="black", width=110, command=self.preencher_edicao_aluno).pack(side="left", padx=2)
        ctk.CTkButton(btns, text="Excluir", fg_color="red", width=110, command=self.excluir_a).pack(side="left", padx=2)
        ctk.CTkButton(btns, text="Voltar", fg_color="gray", width=110, command=self.menu).pack(side="left", padx=2)
        self.grid_a = ctk.CTkTextbox(self, width=850, height=200, font=("Consolas", 11)); self.grid_a.pack(pady=10)
        self.att_a()

    def preencher_edicao_aluno(self):
        id_a = ctk.CTkInputDialog(text="ID do aluno para editar:", title="Editar").get_input()
        if id_a:
            aluno = db.buscar_aluno_por_id(id_a)
            if aluno:
                self.id_aluno_editando = id_a
                self.limpar_campos_a()
                self.ent_nome.insert(0, aluno[1]); self.ent_curso.insert(0, aluno[2])
                self.ent_end.insert(0, aluno[3]); self.ent_mail.insert(0, aluno[4])
                self.ent_tel.insert(0, aluno[5]); self.ent_p_id.insert(0, str(aluno[6]) if aluno[6] else "")
                messagebox.showinfo("Modo Edição", f"Editando ID: {id_a}")
            else: messagebox.showerror("Erro", "ID não encontrado.")

    def salvar_a(self):
        if self.id_aluno_editando:
            db.atualizar_aluno(self.id_aluno_editando, self.ent_nome.get(), self.ent_curso.get(), self.ent_end.get(), self.ent_mail.get(), self.ent_tel.get(), self.ent_p_id.get())
            self.id_aluno_editando = None
        else:
            db.inserir_aluno(self.ent_nome.get(), self.ent_curso.get(), self.ent_end.get(), self.ent_mail.get(), self.ent_tel.get(), self.ent_p_id.get())
        self.att_a(); self.limpar_campos_a()

    def excluir_a(self):
        id_a = ctk.CTkInputDialog(text="ID para excluir:", title="Excluir").get_input()
        if id_a: 
            if messagebox.askyesno("Confirmar", "Deseja excluir este aluno?"):
                db.excluir_aluno(id_a); self.att_a()

    def att_a(self):
        self.grid_a.delete("0.0", "end")
        header = f"{'ID':<4} | {'ALUNO':<25} | {'CURSO':<15} | {'PROFESSOR':<20}\n"
        self.grid_a.insert("end", header + "-"*75 + "\n")
        for a in db.selecionar_alunos():
            self.grid_a.insert("end", f"{a[0]:<4} | {a[1]:<25} | {a[2]:<15} | {str(a[6]):<20}\n")

    def limpar_campos_a(self):
        for e in [self.ent_nome, self.ent_curso, self.ent_end, self.ent_mail, self.ent_tel, self.ent_p_id]: e.delete(0, 'end')

    # --- MÉTODOS ORIGINAIS (PROFESSORES) ---
    def tela_professores(self):
        self.limpar_tela()
        ctk.CTkLabel(self, text="GESTÃO DE PROFESSORES", font=("Roboto", 20)).pack(pady=10)
        self.p_nome = ctk.CTkEntry(self, placeholder_text="Nome", width=500); self.p_nome.pack(pady=5)
        self.p_disc = ctk.CTkEntry(self, placeholder_text="Disciplina", width=500); self.p_disc.pack(pady=5)
        f_h = ctk.CTkFrame(self, fg_color="transparent"); f_h.pack(pady=5)
        self.p_dia = ctk.CTkEntry(f_h, placeholder_text="Dia", width=245); self.p_dia.pack(side="left", padx=5)
        self.p_hora = ctk.CTkEntry(f_h, placeholder_text="Hora", width=245); self.p_hora.pack(side="left", padx=5)
        btns = ctk.CTkFrame(self, fg_color="transparent"); btns.pack(pady=10)
        ctk.CTkButton(btns, text="Salvar", fg_color="green", width=110, command=self.salvar_p).pack(side="left", padx=2)
        ctk.CTkButton(btns, text="Editar", fg_color="orange", text_color="black", width=110, command=self.preencher_edicao_professor).pack(side="left", padx=2)
        ctk.CTkButton(btns, text="Excluir", fg_color="red", width=110, command=self.excluir_p).pack(side="left", padx=2)
        ctk.CTkButton(btns, text="Voltar", fg_color="gray", width=110, command=self.menu).pack(side="left", padx=2)
        self.grid_p = ctk.CTkTextbox(self, width=850, height=300, font=("Consolas", 11)); self.grid_p.pack(pady=10)
        self.att_p()

    def preencher_edicao_professor(self):
        id_p = ctk.CTkInputDialog(text="ID professor para editar:", title="Editar").get_input()
        if id_p:
            p = db.buscar_professor_por_id(id_p)
            if p:
                self.id_prof_editando = id_p
                self.p_nome.delete(0, 'end'); self.p_nome.insert(0, p[1])
                self.p_disc.delete(0, 'end'); self.p_disc.insert(0, p[2])
                self.p_dia.delete(0, 'end'); self.p_dia.insert(0, p[3])
                self.p_hora.delete(0, 'end'); self.p_hora.insert(0, p[4])
            else: messagebox.showerror("Erro", "ID não encontrado.")

    def salvar_p(self):
        if self.id_prof_editando:
            db.atualizar_professor(self.id_prof_editando, self.p_nome.get(), self.p_disc.get(), self.p_dia.get(), self.p_hora.get())
            self.id_prof_editando = None
        else:
            db.inserir_professor(self.p_nome.get(), self.p_disc.get(), self.p_dia.get(), self.p_hora.get())
        self.att_p()
        self.p_nome.delete(0, 'end'); self.p_disc.delete(0, 'end'); self.p_dia.delete(0, 'end'); self.p_hora.delete(0, 'end')

    def excluir_p(self):
        id_p = ctk.CTkInputDialog(text="ID do professor para excluir:", title="Excluir").get_input()
        if id_p:
            if messagebox.askyesno("Confirmar", f"Tem certeza que deseja excluir o ID {id_p}?"):
                db.excluir_professor(id_p); self.att_p()

    def att_p(self):
        self.grid_p.delete("0.0", "end")
        header = f"{'ID':<4} | {'NOME':<25} | {'DISCIPLINA':<20} | {'DIA':<10} | {'HORA':<10}\n"
        self.grid_p.insert("end", header + "-"*75 + "\n")
        for p in db.selecionar_professores():
            self.grid_p.insert("end", f"{p[0]:<4} | {p[1]:<25} | {p[2]:<20} | {p[3]:<10} | {p[4]:<10}\n")

if __name__ == "__main__":
    App().mainloop()