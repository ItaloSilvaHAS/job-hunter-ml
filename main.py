#!/usr/bin/env python3
"""
Agente Caçador de Oportunidades Inteligente
===========================================
Um bot inteligente que realiza web scraping em sites de emprego,
utiliza Machine Learning para classificar oportunidades e envia
alertas personalizados ao usuário.
"""
import sys
import os
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.scraper import JobScraper
from src.preferences import UserPreferences
from src.classifier import JobClassifier
from src.alerts import AlertSystem


def show_banner():
    """Exibe banner do programa"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║        🎯 AGENTE CAÇADOR DE OPORTUNIDADES INTELIGENTE        ║
║                                                              ║
║   Web Scraping + Machine Learning + Alertas Personalizados  ║
╚══════════════════════════════════════════════════════════════╝
    """)


def show_menu():
    """Exibe menu principal"""
    print("\n📋 MENU PRINCIPAL")
    print("-" * 40)
    print("1. 🔍 Buscar novas oportunidades")
    print("2. ⚙️  Configurar preferências")
    print("3. 📊 Ver preferências atuais")
    print("4. 🤖 Treinar modelo ML")
    print("5. 📧 Testar envio de e-mail")
    print("6. 🚀 Executar busca completa")
    print("0. ❌ Sair")
    print("-" * 40)
    return input("Escolha uma opção: ").strip()


def search_opportunities(scraper, classifier, prefs):
    """Busca e classifica oportunidades"""
    print("\n🔍 Buscando oportunidades...")
    
    new_jobs, all_jobs = scraper.get_new_jobs()
    
    print(f"   📥 Total de vagas coletadas: {len(all_jobs)}")
    print(f"   ✨ Novas vagas: {len(new_jobs)}")
    
    if not all_jobs:
        print("   ❌ Nenhuma vaga encontrada")
        return []
    
    print("\n🤖 Classificando por relevância...")
    top_jobs = classifier.get_top_opportunities(all_jobs, prefs.preferences, min_score=50)
    
    return top_jobs


def run_full_search(scraper, classifier, prefs, alerts):
    """Executa busca completa com notificação"""
    print("\n🚀 EXECUTANDO BUSCA COMPLETA")
    print("=" * 50)
    
    if not classifier.model:
        print("\n⚠️  Modelo não treinado. Treinando agora...")
        classifier.train(prefs.preferences)
    
    top_jobs = search_opportunities(scraper, classifier, prefs)
    
    alerts.notify(top_jobs, prefs.preferences)
    
    return top_jobs


def main():
    """Função principal do agente"""
    load_dotenv()
    
    show_banner()
    
    scraper = JobScraper()
    prefs = UserPreferences()
    classifier = JobClassifier()
    alerts = AlertSystem()
    
    if not classifier.model:
        print("🤖 Treinando modelo de Machine Learning...")
        classifier.train(prefs.preferences)
        print("✅ Modelo treinado com sucesso!")
    
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        if arg in ['--run', '-r', 'run']:
            run_full_search(scraper, classifier, prefs, alerts)
            return
        elif arg in ['--help', '-h', 'help']:
            print("\nUso: python main.py [opção]")
            print("  --run, -r    Executar busca completa automaticamente")
            print("  --help, -h   Mostrar esta ajuda")
            return
    
    while True:
        choice = show_menu()
        
        if choice == '1':
            top_jobs = search_opportunities(scraper, classifier, prefs)
            alerts.print_opportunities(top_jobs)
            
        elif choice == '2':
            prefs.configure_interactive()
            print("\n🤖 Retreinando modelo com novas preferências...")
            classifier.train(prefs.preferences)
            print("✅ Modelo atualizado!")
            
        elif choice == '3':
            prefs.display()
            
        elif choice == '4':
            print("\n🤖 Treinando modelo de Machine Learning...")
            classifier.train(prefs.preferences)
            print("✅ Modelo treinado com sucesso!")
            
        elif choice == '5':
            email = prefs.get('email_notificacao')
            if not email:
                email = input("Digite o e-mail de teste: ").strip()
            
            test_job = {
                'titulo': 'Vaga de Teste',
                'empresa': 'Empresa Teste',
                'localizacao': 'Remoto',
                'salario': '10000-15000',
                'tipo': 'CLT',
                'remoto': True,
                'descricao': 'Esta é uma vaga de teste para verificar o sistema de alertas.',
                'relevancia': 85
            }
            alerts.send_email(email, [test_job])
            
        elif choice == '6':
            run_full_search(scraper, classifier, prefs, alerts)
            
        elif choice == '0':
            print("\n👋 Até logo! Boa sorte na busca por oportunidades!")
            break
        
        else:
            print("\n❌ Opção inválida. Tente novamente.")


if __name__ == "__main__":
    main()
