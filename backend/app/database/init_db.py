from sqlalchemy.orm import Session
from app.database.session import engine
from app.database.base_models import Base, Subject, Topic

def init_db(db: Session):
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Check if data already exists
    if db.query(Subject).first():
        return

    subjects_data = {
        "Língua Portuguesa": ["Compreensão de Texto", "Tipologia Textual", "Ortografia", "Acentuação", "Morfologia", "Sintaxe", "Pontuação", "Concordância", "Regência", "Crase"],
        "Raciocínio Lógico": ["Estruturas Lógicas", "Lógica de Argumentação", "Diagramas Lógicos", "Probabilidade", "Análise Combinatória"],
        "Informática": ["Sistemas Operacionais", "Suíte Office", "Segurança da Informação", "Redes de Computadores", "Nuvem"],
        "Direito Constitucional": ["Princípios Fundamentais", "Direitos e Garantias Fundamentais", "Organização do Estado", "Poder Executivo", "Poder Legislativo", "Poder Judiciário"],
        "Direito Administrativo": ["Organização Administrativa", "Atos Administrativos", "Agentes Públicos", "Poderes da Administração", "Licitações", "Contratos Administrativos", "Responsabilidade Civil do Estado"],
        "Lei Orgânica do DF": ["Fundamentos da Organização", "Organização do DF", "Organização dos Poderes", "Tributação e Orçamento"],
        "Realidade do DF": ["História do DF", "Geografia do DF", "Economia do DF"],
        "Administração Geral": ["Processo Administrativo", "Planejamento", "Organização", "Direção", "Controle", "Gestão de Pessoas", "Gestão de Projetos"],
        "AFO": ["Orçamento Público", "LDO", "LOA", "PPA", "Receita Pública", "Despesa Pública"],
        "Arquivologia": ["Conceitos Fundamentais", "Gestão de Documentos", "Tipologias Documentais", "Preservação"],
    }

    for sub_name, topics in subjects_data.items():
        subject = Subject(name=sub_name)
        db.add(subject)
        db.flush() # To get subject.id
        
        for topic_name in topics:
            topic = Topic(name=topic_name, subject_id=subject.id)
            db.add(topic)
    
    db.commit()

if __name__ == "__main__":
    from app.database.session import SessionLocal
    db = SessionLocal()
    init_db(db)
    db.close()
