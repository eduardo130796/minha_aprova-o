Documentação Oficial — Sistema Minha Aprovação
Visão Geral
O sistema Minha Aprovação será uma plataforma inteligente de preparação para concursos públicos com foco em:
•	Motivação contínua
•	Sensação visual de progresso
•	Fechamento de edital
•	Evolução por matéria
•	Revisões automáticas
•	Inteligência de desempenho
•	Gamificação
•	IA motivacional e estratégica
•	Integração futura com WhatsApp
O objetivo principal NÃO é apenas registrar estudos.
O objetivo central do sistema é:
Fazer o usuário sentir visualmente que está cada vez mais próximo da aprovação.
________________________________________
Objetivos do Produto
Objetivo principal
Criar um sistema de estudos inteligente e motivacional que:
•	acompanhe evolução automaticamente
•	minimize entradas manuais
•	mantenha consistência
•	motive diariamente
•	gere percepção clara de progresso
•	utilize IA como coach de estudos
________________________________________
Filosofia do Sistema
Entrada mínima → inteligência máxima
O usuário NÃO deve precisar preencher:
•	cronogramas complexos
•	dezenas de formulários
•	tempo detalhado de estudo
•	múltiplos controles manuais
O sistema deve inferir automaticamente:
•	evolução
•	domínio
•	revisões
•	desempenho
•	prioridades
•	alertas
•	motivação
com base em poucos inputs.
________________________________________
Público-Alvo
•	Concurseiros iniciantes
•	Concurseiros intermediários
•	Usuários focados em concursos do DF
•	Usuários focados em concursos administrativos
•	Estudantes que precisam de motivação contínua
•	Usuários que estudam por questões
________________________________________
Tecnologias Oficiais
Frontend
•	React
•	TypeScript
•	TailwindCSS
•	Framer Motion
•	React Query
•	Zustand
________________________________________
Backend
•	FastAPI
•	Python
•	SQLAlchemy
•	Pydantic
•	Alembic
________________________________________
Banco de Dados
•	PostgreSQL
________________________________________
Hospedagem
•	Vercel (frontend)
•	Railway/Render/Docker VPS (backend)
________________________________________
IA
Inicialmente:
•	Gemini API gratuita
Arquitetura híbrida:
•	regras locais
•	automações
•	IA apenas para humanização de mensagens
________________________________________
Mensageria
Stack oficial do WhatsApp
O sistema de WhatsApp será desenvolvido em Node.js.
Objetivo:
•	aproveitar experiência já existente no projeto de validação de números
•	facilitar integração com bibliotecas de WhatsApp
•	separar responsabilidades da aplicação principal
________________________________________
Arquitetura oficial
Frontend:
•	React
Backend principal:
•	FastAPI
Microserviço WhatsApp:
•	Node.js
Banco:
•	PostgreSQL
________________________________________
Objetivo do microserviço Node.js
Responsável por:
•	envio de mensagens
•	conexão WhatsApp
•	gerenciamento de sessão
•	filas de mensagens
•	status de entrega
•	workers de envio
•	integração futura com IA
________________________________________
Tecnologias previstas
•	Node.js
•	TypeScript
•	Baileys ou Evolution API
•	BullMQ
•	Redis futuramente
________________________________________
Comunicação entre serviços
FastAPI será responsável pela lógica.
Node.js será responsável pelo envio.
Fluxo:
FastAPI
→ gera recomendação
→ cria evento/mensagem
→ envia para fila
→ Node.js processa
→ WhatsApp envia
________________________________________
Estratégia inicial
Inicialmente:
•	mensagens simples
•	foco diário
•	revisões
•	motivação
Sem:
•	chatbot complexo
•	conversa contínua
•	IA conversacional
________________________________________
Tipos de mensagens
Motivacional
Exemplo:
•	incentivo
•	streak
•	progresso
________________________________________
Cobrança
Exemplo:
•	ausência
•	queda de ritmo
•	revisão atrasada
________________________________________
Estratégica
Exemplo:
•	foco do dia
•	tópicos fracos
•	matéria prioritária
________________________________________
Informativa
Exemplo:
•	evolução semanal
•	percentual do edital
•	quantidade de questões
________________________________________
Frequência oficial
Máximo:
•	2 mensagens por dia
Evitar:
•	spam
•	excesso de notificações
•	fadiga do usuário
________________________________________
Objetivo psicológico do WhatsApp
O WhatsApp NÃO será apenas notificações.
O objetivo será:
•	criar pressão positiva
•	manter consistência
•	reforçar hábito
•	aumentar motivação
•	gerar sensação de acompanhamento
________________________________________
Estrutura futura preparada
O sistema já deve nascer preparado para:
•	múltiplos canais
•	Telegram
•	Discord
•	push notifications
•	email
Mesmo que inicialmente apenas WhatsApp seja implementado.
________________________________________
Estrutura futura de filas
Tabela futura:
whatsapp_queue
Campos previstos:
•	id
•	type
•	priority
•	payload
•	status
•	scheduled_at
•	sent_at
•	created_at
________________________________________
Estrutura futura de sessões
Tabela futura:
whatsapp_sessions
________________________________________
Estratégia oficial da IA no WhatsApp
O backend define:
•	prioridade
•	momento ideal
•	conteúdo estratégico
•	contexto do usuário
A IA apenas:
•	humaniza
•	motiva
•	reformula mensagem
________________________________________
Regra importante
Evitar depender completamente de IA.
A maior parte do sistema deve funcionar apenas com:
•	regras de negócio
•	automações
•	lógica estratégica
A IA entra apenas para aumentar:
•	naturalidade
•	motivação
•	engajamento
________________________________________
Objetivo final do WhatsApp
Transformar o sistema em:
•	coach de estudos
•	central de acompanhamento
•	mecanismo de consistência
•	sistema de cobrança inteligente
•	reforço motivacional contínuo
________________________________________
Estrutura Geral do Sistema
Módulos principais
1.	Dashboard principal
2.	Sessões de estudo
3.	Sessões de estudo
4.	Evolução de edital
5.	Revisões automáticas
6.	Gamificação
7.	Analytics
8.	IA motivacional
9.	Sistema de notificações
10.	WhatsApp
11.	Perfil do usuário
12.	Rankings futuros
13.	Questões futuras
________________________________________
Fluxo Principal do Usuário
Fluxo diário
O usuário:
1.	Abre o dashboard
2.	Visualiza evolução
3.	Recebe direcionamento
4.	Registra questões respondidas
5.	Sistema recalcula tudo automaticamente
6.	Revisões são agendadas automaticamente
7.	IA gera motivação e direcionamento
8.	Dashboard mostra progresso atualizado
________________________________________
Inputs Oficiais do Usuário
Inputs obrigatórios da sessão
Matéria
Selectbox.
Exemplos:
•	Português
•	Administrativo
•	Constitucional
________________________________________
Assunto
Dependente da matéria.
Exemplo:
Português:
•	Crase
•	Concordância
•	Interpretação
________________________________________
Tópico
Dependente do assunto.
Exemplo:
Concordância:
•	Concordância verbal
•	Concordância nominal
________________________________________
Quantidade de questões
Número inteiro.
________________________________________
Quantidade de acertos
Número inteiro.
________________________________________
Inputs opcionais futuros
•	tempo estudado
•	dificuldade
•	banca
•	observações
•	fonte
Inicialmente NÃO implementar.
________________________________________
Estrutura Hierárquica do Conteúdo
Estrutura oficial
Concurso
├── Matéria
│   ├── Assunto
│   │   ├── Tópico
________________________________________
Sistema de Evolução
Evolução por tópico
Cada tópico possuirá:
•	percentual de domínio
•	taxa de acerto
•	quantidade de questões
•	última revisão
•	nível de retenção
________________________________________
Evolução por assunto
Calculada automaticamente pela média ponderada dos tópicos.
________________________________________
Evolução por matéria
Calculada automaticamente pela média ponderada dos assuntos.
________________________________________
Evolução do edital
Principal indicador visual do sistema.
Representa:
•	percentual dominado do edital inteiro
•	percentual estudado
•	percentual revisado
________________________________________
Regra Oficial de Domínio
Fórmula inicial
Domínio do tópico:
(acertos / questões) * peso de retenção
________________________________________
Peso de retenção
Quanto mais tempo sem revisar:
•	menor retenção
•	menor domínio efetivo
________________________________________
Exemplo
Usuário:
•	100 questões
•	80 acertos
•	sem revisar há muito tempo
Domínio visual pode cair:
80% → 62%
________________________________________
Sistema de Revisão
Revisão automática
O usuário NÃO agenda revisões.
O sistema agenda automaticamente.
________________________________________
Modelo inicial
Após estudar um tópico:
•	revisão 24h
•	revisão 7 dias
•	revisão 30 dias
________________________________________
Regra futura
Implementar modelo adaptativo.
Exemplo:
•	tópicos fracos revisam mais cedo
•	tópicos fortes revisam menos
________________________________________
Sistema de Motivação
Principal diferencial do sistema
O dashboard deve gerar:
•	dopamina
•	sensação de avanço
•	proximidade da aprovação
•	vontade de continuar
________________________________________
Componentes visuais obrigatórios
Barra do edital
Mostrar:
Edital concluído: 42%
________________________________________
Heatmap
Mostrar consistência diária.
________________________________________
Evolução por matéria
Exemplo:
Português → 67%
Administrativo → 51%
________________________________________
Árvore visual do edital
Mostrar:
•	matérias
•	assuntos
•	tópicos
•	progresso individual
________________________________________
Cards motivacionais
Exemplos:
•	Você evoluiu esta semana
•	Português está forte
•	Administrativo precisa de atenção
________________________________________
IA do Sistema
Função da IA
A IA NÃO será responsável pela lógica principal.
A IA será responsável por:
•	humanizar mensagens
•	motivar
•	cobrar
•	incentivar
•	resumir progresso
•	gerar dicas
________________________________________
Arquitetura da IA
Backend decide
O backend determinará:
•	o que estudar
•	o que revisar
•	prioridades
•	pontos fracos
•	frequência
•	alertas
________________________________________
IA transforma em linguagem natural
Exemplo:
Input:
{
  "usuario_sumiu": true,
  "dias_sem_estudar": 3,
  "topico_fraco": "Crase"
}
Output:
Você caiu o ritmo nos últimos dias.
Uma revisão rápida de Crase hoje já ajuda a manter sua evolução.
________________________________________
Tipos de Mensagem da IA
Motivacional
•	incentivo
•	reconhecimento
•	progresso
________________________________________
Cobrança
•	ausência
•	queda de rendimento
•	revisões atrasadas
________________________________________
Estratégica
•	tópicos fracos
•	foco do dia
•	revisão prioritária
________________________________________
Informativa
•	evolução
•	desempenho
•	comparação histórica
________________________________________
WhatsApp
Objetivo
Criar retenção diária.
________________________________________
Tipos de mensagens
•	bom dia motivacional
•	foco do dia
•	revisão pendente
•	alerta de consistência
•	evolução semanal
•	frases motivacionais
________________________________________
Frequência inicial
Máximo:
•	2 mensagens por dia
________________________________________
Gamificação
Sistema de streak
Dias consecutivos estudando.
________________________________________
Conquistas
Exemplos:
•	7 dias seguidos
•	1000 questões
•	80% em Português
•	50 tópicos concluídos
________________________________________
Níveis
Futuro:
•	iniciante
•	consistente
•	avançado
•	elite
________________________________________
Dashboard Oficial
Objetivo visual
Transmitir:
•	progresso
•	controle
•	clareza
•	motivação
•	proximidade da aprovação
________________________________________
Estrutura oficial do dashboard
Topo
•	saudação IA
•	progresso do edital
•	streak
•	meta diária
________________________________________
Centro
•	árvore do edital
•	gráfico de evolução
•	mapa de matérias
________________________________________
Lateral
•	revisões pendentes
•	foco do dia
•	alertas IA
•	pontos fracos
________________________________________
Layout
Regra oficial
O layout aprovado NÃO deve ser alterado estruturalmente.
Mudanças futuras apenas:
•	melhorias visuais pequenas
•	refinamentos
•	animações
•	responsividade
Sem alterar:
•	identidade principal
•	organização geral
•	foco motivacional
________________________________________
Banco de Dados
Estrutura inicial
subjects
Matérias.
________________________________________
topics
Tópicos.
________________________________________
study_sessions
Sessões registradas.
Campos:
•	user_id
•	subject_id
•	topic_id
•	total_questions
•	correct_answers
•	created_at
________________________________________
reviews
Revisões automáticas.
________________________________________
streaks
Controle de consistência.
________________________________________
achievements
Conquistas.
________________________________________
ai_messages
Histórico de mensagens da IA.
________________________________________
notifications
Notificações futuras.
________________________________________
Backend Architecture
Padrão obrigatório
modules/
├── controllers
├── schemas
├── services
├── repositories
├── models
________________________________________
Regra arquitetural obrigatória
Services
Responsáveis pela regra de negócio.
________________________________________
Repositories
Responsáveis apenas por acesso ao banco.
________________________________________
Schemas
Validação de entrada e saída.
________________________________________
Controllers
Responsáveis apenas por HTTP.
________________________________________
Regras Importantes
Não usar lógica no frontend
Toda regra:
•	cálculo
•	domínio
•	retenção
•	IA
•	revisões
•	analytics
fica no backend.
________________________________________
Performance
Estratégia oficial
Pré-calcular indicadores.
Exemplo:
•	evolução por matéria
•	evolução geral
•	dashboard summary
Evitar cálculos pesados em tempo real.
________________________________________
Jobs futuros
Jobs automáticos
•	atualização de retenção
•	geração de revisões
•	envio WhatsApp
•	processamento IA
•	atualização analytics
________________________________________
APIs Principais
Sessão de estudo
POST /study-sessions
________________________________________
Dashboard
GET /dashboard
________________________________________
Evolução
GET /progress
________________________________________
Revisões
GET /reviews
________________________________________
IA
GET /ai/daily-focus
________________________________________
Sistema de Concursos
Estrutura futura
O sistema deve suportar:
•	múltiplos concursos
•	múltiplos editais
•	múltiplos cargos
________________________________________
Concurso inicial
SEDES DF.
________________________________________
Matérias Oficiais Iniciais
Base comum
•	Língua Portuguesa
•	Raciocínio Lógico
•	Informática
•	Atualidades
•	Lei Orgânica do DF
•	Ética no Serviço Público
•	Direito Constitucional
•	Direito Administrativo
•	Legislação da Assistência Social
•	Realidade do DF
________________________________________
Administração
•	Administração Geral
•	Administração Pública
•	Gestão de Pessoas
•	AFO
•	Licitações
•	Arquivologia
•	Gestão de Projetos
•	Gestão por Processos
________________________________________
Roadmap Oficial
Fase 1
•	dashboard
•	registro de estudos
•	evolução visual
•	revisões automáticas
________________________________________
Fase 2
•	IA básica
•	mensagens motivacionais
•	analytics
•	heatmap
________________________________________
Fase 3
•	WhatsApp
•	notificações inteligentes
•	coach IA
________________________________________
Fase 4
•	rankings
•	grupos
•	social
•	comparação
________________________________________
Regra Principal do Projeto
Toda decisão futura deve responder:
Isso aumenta a sensação de progresso e motivação do usuário?
Se não aumentar:
•	não implementar
•	simplificar
•	remover
________________________________________
Estado Atual do Projeto
Situação oficial
Projeto será reconstruído do zero.
Objetivos:
•	arquitetura limpa
•	código sustentável
•	expansibilidade
•	IA futura
•	integração WhatsApp
•	evitar remendos estruturais
________________________________________
Simplificação Inicial
Regra oficial
O sistema será inicialmente de uso pessoal.
Portanto:
•	NÃO haverá autenticação inicialmente
•	NÃO haverá sistema multiusuário inicialmente
•	NÃO haverá cadastro/login inicialmente
Objetivos da simplificação:
•	acelerar desenvolvimento
•	reduzir complexidade
•	focar no núcleo do produto
•	validar experiência do dashboard
•	validar sistema motivacional
•	validar IA
________________________________________
Estrutura Inicial Simplificada
Aplicação single-user
O sistema inicialmente funcionará para apenas um usuário.
Toda estrutura deve, porém, permanecer preparada para futura expansão multiusuário.
________________________________________
Regra Arquitetural Importante
Mesmo sem autenticação inicialmente:
•	manter arquitetura profissional
•	manter separação por módulos
•	manter escalabilidade
•	manter estrutura preparada para múltiplos usuários futuramente
Porém sem implementar:
•	login
•	JWT
•	refresh token
•	RBAC
•	permissões
•	sessão
________________________________________
Estratégia Recomendada
MVP focado
O foco inicial deve ser:
•	dashboard
•	evolução visual
•	revisões
•	IA
•	motivação
•	consistência
•	experiência de uso
Sem gastar tempo inicial com:
•	autenticação
•	segurança complexa
•	multiusuário
•	onboarding
•	gerenciamento de contas
________________________________________
Diretriz Final
O sistema Minha Aprovação deve se comportar como:
•	painel de evolução
•	coach inteligente
•	central de motivação
•	sistema estratégico de aprovação
E NÃO apenas como um registrador de estudos.

