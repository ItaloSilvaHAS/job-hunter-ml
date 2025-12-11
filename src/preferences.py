"""
Módulo de gerenciamento de preferências do usuário
"""
import json
import os


class UserPreferences:
    """Gerencia as preferências do usuário para filtragem de vagas"""
    
    DEFAULT_PREFERENCES = {
        "palavras_chave": ["python", "desenvolvedor", "machine learning", "dados"],
        "localizacoes": ["São Paulo", "Remoto"],
        "salario_minimo": 5000,
        "salario_maximo": 30000,
        "tipos_contrato": ["CLT", "PJ"],
        "aceita_remoto": True,
        "palavras_excluir": [],
        "email_notificacao": "",
        "telegram_chat_id": ""
    }
    
    def __init__(self, config_file="config/preferences.json"):
        self.config_file = config_file
        self.preferences = self.load_preferences()
    
    def load_preferences(self):
        """Carrega preferências do arquivo ou cria com valores padrão"""
        config_dir = os.path.dirname(self.config_file)
        if config_dir:
            os.makedirs(config_dir, exist_ok=True)
            
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
                preferences = self.DEFAULT_PREFERENCES.copy()
                preferences.update(loaded)
                return preferences
        else:
            self.save_preferences(self.DEFAULT_PREFERENCES)
            return self.DEFAULT_PREFERENCES.copy()
    
    def save_preferences(self, preferences=None):
        """Salva preferências no arquivo"""
        if preferences is None:
            preferences = self.preferences
        
        config_dir = os.path.dirname(self.config_file)
        if config_dir:
            os.makedirs(config_dir, exist_ok=True)
            
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(preferences, f, ensure_ascii=False, indent=2)
    
    def get(self, key, default=None):
        """Obtém uma preferência específica"""
        return self.preferences.get(key, default)
    
    def set(self, key, value):
        """Define uma preferência específica"""
        self.preferences[key] = value
        self.save_preferences()
    
    def update(self, updates):
        """Atualiza múltiplas preferências"""
        self.preferences.update(updates)
        self.save_preferences()
    
    def display(self):
        """Exibe as preferências atuais de forma legível"""
        print("\n=== Suas Preferências Atuais ===")
        print(f"Palavras-chave: {', '.join(self.preferences['palavras_chave'])}")
        print(f"Localizações preferidas: {', '.join(self.preferences['localizacoes'])}")
        print(f"Faixa salarial: R${self.preferences['salario_minimo']:,} - R${self.preferences['salario_maximo']:,}")
        print(f"Tipos de contrato: {', '.join(self.preferences['tipos_contrato'])}")
        print(f"Aceita remoto: {'Sim' if self.preferences['aceita_remoto'] else 'Não'}")
        if self.preferences['palavras_excluir']:
            print(f"Palavras a excluir: {', '.join(self.preferences['palavras_excluir'])}")
        print("=" * 35)
    
    def configure_interactive(self):
        """Configuração interativa das preferências"""
        print("\n=== Configuração de Preferências ===\n")
        
        keywords = input(f"Palavras-chave (separadas por vírgula) [{', '.join(self.preferences['palavras_chave'])}]: ").strip()
        if keywords:
            self.preferences['palavras_chave'] = [k.strip() for k in keywords.split(',')]
        
        locations = input(f"Localizações preferidas (separadas por vírgula) [{', '.join(self.preferences['localizacoes'])}]: ").strip()
        if locations:
            self.preferences['localizacoes'] = [l.strip() for l in locations.split(',')]
        
        min_salary = input(f"Salário mínimo [{self.preferences['salario_minimo']}]: ").strip()
        if min_salary:
            self.preferences['salario_minimo'] = int(min_salary)
        
        max_salary = input(f"Salário máximo [{self.preferences['salario_maximo']}]: ").strip()
        if max_salary:
            self.preferences['salario_maximo'] = int(max_salary)
        
        contract_types = input(f"Tipos de contrato (CLT, PJ, Estágio) [{', '.join(self.preferences['tipos_contrato'])}]: ").strip()
        if contract_types:
            self.preferences['tipos_contrato'] = [t.strip() for t in contract_types.split(',')]
        
        remote = input(f"Aceita trabalho remoto? (s/n) [{'s' if self.preferences['aceita_remoto'] else 'n'}]: ").strip().lower()
        if remote:
            self.preferences['aceita_remoto'] = remote == 's'
        
        email = input(f"E-mail para notificações [{self.preferences['email_notificacao']}]: ").strip()
        if email:
            self.preferences['email_notificacao'] = email
        
        self.save_preferences()
        print("\nPreferências salvas com sucesso!")
        self.display()


if __name__ == "__main__":
    prefs = UserPreferences()
    prefs.display()
