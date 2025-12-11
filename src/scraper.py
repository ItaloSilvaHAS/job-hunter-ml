"""
Modulo de Web Scraping para coletar vagas de emprego
Suporta dados de demonstracao e scraping real de APIs publicas
"""
import requests
from bs4 import BeautifulSoup
import json
import os
from datetime import datetime
import hashlib
import re
import time


class JobScraper:
    """Classe para realizar web scraping de vagas de emprego"""
    
    def __init__(self, data_dir="data", use_real_sources=True):
        self.data_dir = data_dir
        self.jobs_file = os.path.join(data_dir, "jobs.json")
        self.use_real_sources = use_real_sources
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/html',
            'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7'
        }
        os.makedirs(data_dir, exist_ok=True)
        
    def generate_job_id(self, job):
        """Gera um ID unico para a vaga baseado no titulo e empresa"""
        unique_string = f"{job.get('titulo', '')}-{job.get('empresa', '')}-{job.get('localizacao', '')}"
        return hashlib.md5(unique_string.encode()).hexdigest()[:12]
    
    def load_existing_jobs(self):
        """Carrega vagas ja salvas para evitar duplicatas"""
        if os.path.exists(self.jobs_file):
            try:
                with open(self.jobs_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return []
        return []
    
    def save_jobs(self, jobs):
        """Salva vagas no arquivo JSON"""
        with open(self.jobs_file, 'w', encoding='utf-8') as f:
            json.dump(jobs, f, ensure_ascii=False, indent=2)
    
    def scrape_github_jobs_api(self, keywords=None):
        """
        Scrape de vagas usando APIs publicas de emprego
        Usa a API do RemoteOK (gratuita e publica)
        """
        jobs = []
        
        try:
            print("   Buscando vagas em RemoteOK...")
            url = "https://remoteok.com/api"
            response = requests.get(url, headers=self.headers, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            
            for item in data[1:21]:
                if not isinstance(item, dict):
                    continue
                    
                salary_str = ""
                if item.get('salary_min') and item.get('salary_max'):
                    salary_str = f"{item.get('salary_min', 0)}-{item.get('salary_max', 0)}"
                
                job = {
                    "titulo": item.get('position', 'N/A'),
                    "empresa": item.get('company', 'N/A'),
                    "localizacao": item.get('location', 'Remoto'),
                    "salario": salary_str,
                    "descricao": self.clean_html(item.get('description', '')),
                    "tipo": "Remoto",
                    "remoto": True,
                    "url": item.get('url', ''),
                    "tags": item.get('tags', []),
                    "data_publicacao": item.get('date', datetime.now().strftime("%Y-%m-%d")),
                    "fonte": "RemoteOK"
                }
                job['id'] = self.generate_job_id(job)
                jobs.append(job)
                
            print(f"   Encontradas {len(jobs)} vagas em RemoteOK")
            
        except requests.RequestException as e:
            print(f"   Erro ao acessar RemoteOK: {e}")
        except (json.JSONDecodeError, KeyError) as e:
            print(f"   Erro ao processar dados: {e}")
        
        return jobs
    
    def clean_html(self, text):
        """Remove tags HTML do texto"""
        if not text:
            return ""
        soup = BeautifulSoup(text, 'lxml')
        clean = soup.get_text(separator=' ')
        clean = re.sub(r'\s+', ' ', clean).strip()
        return clean[:500]
    
    def scrape_sample_jobs(self):
        """
        Vagas de exemplo para demonstracao
        Usadas quando APIs externas nao estao disponiveis
        """
        sample_jobs = [
            {
                "titulo": "Desenvolvedor Python Senior",
                "empresa": "TechCorp Brasil",
                "localizacao": "Sao Paulo - SP",
                "salario": "12000-18000",
                "descricao": "Desenvolvedor Python com experiencia em Django, FastAPI, Machine Learning e automacao. Conhecimento em AWS e Docker e desejavel.",
                "tipo": "CLT",
                "remoto": True,
                "data_publicacao": datetime.now().strftime("%Y-%m-%d"),
                "fonte": "Demo"
            },
            {
                "titulo": "Analista de Dados Junior",
                "empresa": "DataInsights",
                "localizacao": "Rio de Janeiro - RJ",
                "salario": "4000-6000",
                "descricao": "Analista de dados com conhecimento em Python, SQL e ferramentas de BI. Pandas e Numpy sao diferenciais.",
                "tipo": "CLT",
                "remoto": False,
                "data_publicacao": datetime.now().strftime("%Y-%m-%d"),
                "fonte": "Demo"
            },
            {
                "titulo": "Engenheiro de Machine Learning",
                "empresa": "AI Solutions",
                "localizacao": "Remoto",
                "salario": "15000-25000",
                "descricao": "Engenheiro ML com experiencia em TensorFlow, PyTorch, scikit-learn. Deep Learning e NLP sao essenciais.",
                "tipo": "PJ",
                "remoto": True,
                "data_publicacao": datetime.now().strftime("%Y-%m-%d"),
                "fonte": "Demo"
            },
            {
                "titulo": "Desenvolvedor Full Stack",
                "empresa": "StartupX",
                "localizacao": "Belo Horizonte - MG",
                "salario": "8000-12000",
                "descricao": "Desenvolvedor full stack com React, Node.js e Python. Experiencia com APIs REST e bancos NoSQL.",
                "tipo": "CLT",
                "remoto": True,
                "data_publicacao": datetime.now().strftime("%Y-%m-%d"),
                "fonte": "Demo"
            },
            {
                "titulo": "DevOps Engineer",
                "empresa": "CloudTech",
                "localizacao": "Sao Paulo - SP",
                "salario": "10000-16000",
                "descricao": "DevOps com experiencia em Kubernetes, Docker, CI/CD, Terraform. AWS ou GCP obrigatorio.",
                "tipo": "CLT",
                "remoto": True,
                "data_publicacao": datetime.now().strftime("%Y-%m-%d"),
                "fonte": "Demo"
            },
            {
                "titulo": "Cientista de Dados",
                "empresa": "BigData Corp",
                "localizacao": "Curitiba - PR",
                "salario": "11000-17000",
                "descricao": "Cientista de dados com Python, R, SQL. Machine Learning, estatistica avancada e visualizacao de dados.",
                "tipo": "CLT",
                "remoto": False,
                "data_publicacao": datetime.now().strftime("%Y-%m-%d"),
                "fonte": "Demo"
            },
            {
                "titulo": "Desenvolvedor Backend Python",
                "empresa": "FinTech Solutions",
                "localizacao": "Sao Paulo - SP",
                "salario": "9000-14000",
                "descricao": "Desenvolvedor backend com Python, Django/FastAPI. Experiencia com microservicos e bancos relacionais.",
                "tipo": "CLT",
                "remoto": True,
                "data_publicacao": datetime.now().strftime("%Y-%m-%d"),
                "fonte": "Demo"
            },
            {
                "titulo": "Estagiario de Desenvolvimento",
                "empresa": "TechStartup",
                "localizacao": "Porto Alegre - RS",
                "salario": "1500-2500",
                "descricao": "Estagio em desenvolvimento de software. Conhecimento basico em Python ou JavaScript. Vontade de aprender.",
                "tipo": "Estagio",
                "remoto": False,
                "data_publicacao": datetime.now().strftime("%Y-%m-%d"),
                "fonte": "Demo"
            }
        ]
        
        for job in sample_jobs:
            job['id'] = self.generate_job_id(job)
            
        return sample_jobs
    
    def scrape_website(self, url, selectors):
        """
        Scraping generico de website
        
        Args:
            url: URL do site para fazer scraping
            selectors: Dicionario com seletores CSS para cada campo
                       Ex: {'container': '.job-card', 'titulo': 'h2.title', ...}
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'lxml')
            jobs = []
            
            containers = soup.select(selectors.get('container', '.job'))
            
            for container in containers[:20]:
                try:
                    job = {
                        "titulo": self.extract_text(container, selectors.get('titulo', 'h2')),
                        "empresa": self.extract_text(container, selectors.get('empresa', '.company')),
                        "localizacao": self.extract_text(container, selectors.get('localizacao', '.location')),
                        "salario": self.extract_text(container, selectors.get('salario', '.salary')),
                        "descricao": self.extract_text(container, selectors.get('descricao', '.description')),
                        "tipo": "N/A",
                        "remoto": 'remoto' in container.text.lower() or 'remote' in container.text.lower(),
                        "data_publicacao": datetime.now().strftime("%Y-%m-%d"),
                        "fonte": url
                    }
                    job['id'] = self.generate_job_id(job)
                    
                    if job['titulo'] and job['titulo'] != 'N/A':
                        jobs.append(job)
                except Exception:
                    continue
                    
            return jobs
            
        except requests.RequestException as e:
            print(f"Erro ao acessar {url}: {e}")
            return []
    
    def extract_text(self, container, selector):
        """Extrai texto de um seletor CSS"""
        element = container.select_one(selector)
        if element:
            return element.get_text(strip=True)
        return "N/A"
    
    def get_new_jobs(self):
        """Obtem novas vagas e identifica as que sao novas"""
        existing_jobs = self.load_existing_jobs()
        existing_ids = {job['id'] for job in existing_jobs}
        
        scraped_jobs = []
        api_success = False
        
        if self.use_real_sources:
            try:
                real_jobs = self.scrape_github_jobs_api()
                if real_jobs:
                    scraped_jobs.extend(real_jobs)
                    api_success = True
            except Exception as e:
                print(f"   Erro na API: {e}")
        
        if not api_success or not scraped_jobs:
            print("   Usando dados de demonstracao como fallback...")
            demo_jobs = self.scrape_sample_jobs()
            scraped_jobs.extend(demo_jobs)
        
        new_jobs = [job for job in scraped_jobs if job['id'] not in existing_ids]
        
        if new_jobs:
            all_jobs = existing_jobs + new_jobs
            self.save_jobs(all_jobs)
        else:
            all_jobs = existing_jobs if existing_jobs else scraped_jobs
            
        return new_jobs, all_jobs if all_jobs else scraped_jobs


if __name__ == "__main__":
    scraper = JobScraper(use_real_sources=True)
    new_jobs, all_jobs = scraper.get_new_jobs()
    print(f"\nTotal de vagas: {len(all_jobs)}")
    print(f"Novas vagas encontradas: {len(new_jobs)}")
    for job in all_jobs[:5]:
        print(f"  - {job['titulo']} @ {job['empresa']} ({job.get('fonte', 'N/A')})")
