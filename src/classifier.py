"""
Módulo de classificação com Machine Learning
Usa scikit-learn para classificar relevância das vagas
"""
import pickle
import os
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import numpy as np


class JobClassifier:
    """Classificador de relevância de vagas usando ML"""
    
    def __init__(self, model_dir="models"):
        self.model_dir = model_dir
        self.model_file = os.path.join(model_dir, "job_classifier.pkl")
        os.makedirs(model_dir, exist_ok=True)
        
        self.model = None
        self.load_model()
    
    def preprocess_text(self, text):
        """Pré-processa texto para análise"""
        if not text:
            return ""
        text = text.lower()
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def job_to_text(self, job):
        """Converte dados da vaga em texto para análise"""
        parts = [
            job.get('titulo', ''),
            job.get('descricao', ''),
            job.get('empresa', ''),
            job.get('localizacao', ''),
            job.get('tipo', '')
        ]
        return self.preprocess_text(' '.join(parts))
    
    def create_training_data(self, preferences):
        """Cria dados de treinamento baseados nas preferências do usuário"""
        positive_examples = []
        negative_examples = []
        
        keywords = preferences.get('palavras_chave', [])
        locations = preferences.get('localizacoes', [])
        exclude_words = preferences.get('palavras_excluir', [])
        
        for keyword in keywords:
            for location in locations:
                positive_examples.append(f"{keyword} {location} desenvolvedor programador")
                positive_examples.append(f"vaga {keyword} oportunidade {location}")
                positive_examples.append(f"{keyword} sênior pleno {location}")
        
        if exclude_words:
            for word in exclude_words:
                negative_examples.append(f"{word} vaga oportunidade trabalho")
        
        negative_examples.extend([
            "estágio sem experiência básico iniciante",
            "vendedor comercial telemarketing",
            "administrativo recepcionista secretária",
            "motorista entregador logística",
            "limpeza manutenção predial"
        ])
        
        X = positive_examples + negative_examples
        y = [1] * len(positive_examples) + [0] * len(negative_examples)
        
        return X, y
    
    def train(self, preferences):
        """Treina o modelo com base nas preferências do usuário"""
        X, y = self.create_training_data(preferences)
        
        self.model = Pipeline([
            ('tfidf', TfidfVectorizer(
                max_features=1000,
                ngram_range=(1, 2),
                stop_words=None
            )),
            ('classifier', MultinomialNB(alpha=0.1))
        ])
        
        self.model.fit(X, y)
        self.save_model()
        
        return True
    
    def save_model(self):
        """Salva o modelo treinado"""
        if self.model:
            with open(self.model_file, 'wb') as f:
                pickle.dump(self.model, f)
    
    def load_model(self):
        """Carrega modelo salvo"""
        if os.path.exists(self.model_file):
            with open(self.model_file, 'rb') as f:
                self.model = pickle.load(f)
            return True
        return False
    
    def calculate_relevance_score(self, job, preferences):
        """
        Calcula pontuação de relevância da vaga (0-100)
        Combina ML com regras baseadas em preferências
        """
        score = 50
        
        job_text = self.job_to_text(job)
        
        if self.model:
            try:
                ml_prob = self.model.predict_proba([job_text])[0][1]
                score = int(ml_prob * 50)
            except:
                pass
        
        keywords = preferences.get('palavras_chave', [])
        for keyword in keywords:
            if keyword.lower() in job_text:
                score += 10
        
        locations = preferences.get('localizacoes', [])
        job_location = job.get('localizacao', '').lower()
        for loc in locations:
            if loc.lower() in job_location:
                score += 15
                break
        
        if preferences.get('aceita_remoto', True) and job.get('remoto', False):
            score += 10
        
        salary_str = job.get('salario', '')
        if salary_str:
            try:
                salaries = [int(s) for s in re.findall(r'\d+', str(salary_str))]
                if salaries:
                    avg_salary = sum(salaries) / len(salaries)
                    min_pref = preferences.get('salario_minimo', 0)
                    max_pref = preferences.get('salario_maximo', 999999)
                    
                    if min_pref <= avg_salary <= max_pref:
                        score += 15
                    elif avg_salary < min_pref:
                        score -= 10
            except:
                pass
        
        contract_types = preferences.get('tipos_contrato', [])
        job_type = job.get('tipo', '')
        if job_type and any(t.lower() in job_type.lower() for t in contract_types):
            score += 10
        
        exclude_words = preferences.get('palavras_excluir', [])
        for word in exclude_words:
            if word.lower() in job_text:
                score -= 30
        
        return max(0, min(100, score))
    
    def classify_jobs(self, jobs, preferences):
        """Classifica uma lista de vagas e retorna ordenadas por relevância"""
        scored_jobs = []
        
        for job in jobs:
            score = self.calculate_relevance_score(job, preferences)
            job_with_score = job.copy()
            job_with_score['relevancia'] = score
            scored_jobs.append(job_with_score)
        
        scored_jobs.sort(key=lambda x: x['relevancia'], reverse=True)
        
        return scored_jobs
    
    def get_top_opportunities(self, jobs, preferences, min_score=60, limit=10):
        """Retorna as melhores oportunidades acima do score mínimo"""
        classified = self.classify_jobs(jobs, preferences)
        return [job for job in classified if job['relevancia'] >= min_score][:limit]


if __name__ == "__main__":
    from preferences import UserPreferences
    from scraper import JobScraper
    
    prefs = UserPreferences()
    classifier = JobClassifier()
    
    classifier.train(prefs.preferences)
    
    scraper = JobScraper()
    _, all_jobs = scraper.get_new_jobs()
    
    top_jobs = classifier.get_top_opportunities(all_jobs, prefs.preferences)
    
    print("\n=== Top Oportunidades ===")
    for i, job in enumerate(top_jobs, 1):
        print(f"\n{i}. {job['titulo']} @ {job['empresa']}")
        print(f"   Localização: {job['localizacao']}")
        print(f"   Salário: R${job['salario']}")
        print(f"   Relevância: {job['relevancia']}%")
