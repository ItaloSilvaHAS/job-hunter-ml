"""
Módulo de sistema de alertas
Envia notificações por e-mail sobre novas oportunidades
"""
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime


class AlertSystem:
    """Sistema de alertas para notificar sobre novas oportunidades"""
    
    def __init__(self):
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.smtp_user = os.getenv('SMTP_USER', '')
        self.smtp_password = os.getenv('SMTP_PASSWORD', '')
        
    def format_job_html(self, job):
        """Formata uma vaga em HTML para o e-mail"""
        return f"""
        <div style="border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 8px;">
            <h3 style="color: #2c3e50; margin-top: 0;">{job.get('titulo', 'N/A')}</h3>
            <p><strong>Empresa:</strong> {job.get('empresa', 'N/A')}</p>
            <p><strong>Localização:</strong> {job.get('localizacao', 'N/A')}</p>
            <p><strong>Salário:</strong> R${job.get('salario', 'N/A')}</p>
            <p><strong>Tipo:</strong> {job.get('tipo', 'N/A')} {'🏠 Remoto' if job.get('remoto') else '🏢 Presencial'}</p>
            <p><strong>Relevância:</strong> <span style="color: {'green' if job.get('relevancia', 0) >= 70 else 'orange'};">{job.get('relevancia', 0)}%</span></p>
            <p style="color: #666;">{job.get('descricao', '')[:200]}...</p>
        </div>
        """
    
    def format_job_text(self, job):
        """Formata uma vaga em texto simples"""
        return f"""
----------------------------------------
{job.get('titulo', 'N/A')}
Empresa: {job.get('empresa', 'N/A')}
Localização: {job.get('localizacao', 'N/A')}
Salário: R${job.get('salario', 'N/A')}
Tipo: {job.get('tipo', 'N/A')} {'(Remoto)' if job.get('remoto') else '(Presencial)'}
Relevância: {job.get('relevancia', 0)}%
Descrição: {job.get('descricao', '')[:150]}...
----------------------------------------
"""
    
    def create_email_content(self, jobs):
        """Cria conteúdo do e-mail com as vagas"""
        if not jobs:
            return None, None
        
        now = datetime.now().strftime("%d/%m/%Y às %H:%M")
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto;">
            <h1 style="color: #3498db;">🎯 Novas Oportunidades Encontradas!</h1>
            <p>Olá! Encontramos {len(jobs)} nova(s) oportunidade(s) que combinam com suas preferências.</p>
            <p style="color: #666;">Análise realizada em: {now}</p>
            
            {"".join(self.format_job_html(job) for job in jobs)}
            
            <hr style="margin-top: 30px;">
            <p style="color: #888; font-size: 12px;">
                Este e-mail foi enviado automaticamente pelo Agente Caçador de Oportunidades.
                Para ajustar suas preferências, edite o arquivo config/preferences.json
            </p>
        </body>
        </html>
        """
        
        text_content = f"""
🎯 NOVAS OPORTUNIDADES ENCONTRADAS!

Olá! Encontramos {len(jobs)} nova(s) oportunidade(s) que combinam com suas preferências.
Análise realizada em: {now}

{"".join(self.format_job_text(job) for job in jobs)}

---
Este e-mail foi enviado automaticamente pelo Agente Caçador de Oportunidades.
"""
        
        return html_content, text_content
    
    def send_email(self, to_email, jobs):
        """Envia e-mail com as oportunidades encontradas"""
        if not to_email:
            print("⚠️  E-mail de notificação não configurado")
            return False
        
        if not self.smtp_user or not self.smtp_password:
            print("⚠️  Credenciais SMTP não configuradas")
            print("   Configure as variáveis de ambiente:")
            print("   - SMTP_USER: seu e-mail")
            print("   - SMTP_PASSWORD: sua senha de app")
            return False
        
        html_content, text_content = self.create_email_content(jobs)
        if not html_content:
            return False
        
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f'🎯 {len(jobs)} Nova(s) Oportunidade(s) Encontrada(s)!'
        msg['From'] = self.smtp_user
        msg['To'] = to_email
        
        msg.attach(MIMEText(text_content or '', 'plain'))
        msg.attach(MIMEText(html_content or '', 'html'))
        
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            print(f"✅ E-mail enviado com sucesso para {to_email}")
            return True
        except Exception as e:
            print(f"❌ Erro ao enviar e-mail: {e}")
            return False
    
    def print_opportunities(self, jobs):
        """Exibe as oportunidades no console"""
        if not jobs:
            print("\n📭 Nenhuma nova oportunidade relevante encontrada.")
            return
        
        print(f"\n🎯 {len(jobs)} OPORTUNIDADE(S) ENCONTRADA(S):")
        print("=" * 60)
        
        for i, job in enumerate(jobs, 1):
            print(f"\n{i}. {job.get('titulo', 'N/A')}")
            print(f"   🏢 Empresa: {job.get('empresa', 'N/A')}")
            print(f"   📍 Local: {job.get('localizacao', 'N/A')}")
            print(f"   💰 Salário: R${job.get('salario', 'N/A')}")
            print(f"   📋 Tipo: {job.get('tipo', 'N/A')} {'🏠' if job.get('remoto') else ''}")
            print(f"   ⭐ Relevância: {job.get('relevancia', 0)}%")
        
        print("\n" + "=" * 60)
    
    def notify(self, jobs, preferences):
        """Notifica o usuário sobre as oportunidades"""
        self.print_opportunities(jobs)
        
        email = preferences.get('email_notificacao', '')
        if email and jobs:
            self.send_email(email, jobs)


if __name__ == "__main__":
    from preferences import UserPreferences
    from scraper import JobScraper
    from classifier import JobClassifier
    
    prefs = UserPreferences()
    scraper = JobScraper()
    classifier = JobClassifier()
    
    classifier.train(prefs.preferences)
    
    _, all_jobs = scraper.get_new_jobs()
    
    top_jobs = classifier.get_top_opportunities(all_jobs, prefs.preferences, min_score=50)
    
    alert_system = AlertSystem()
    alert_system.notify(top_jobs, prefs.preferences)
