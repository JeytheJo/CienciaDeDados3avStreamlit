# Painel Logístico Olist — Frente 4

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.0%2B-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5.20%2B-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)

**Instituição:** Centro Universitário Santo Agostinho (UNIFSA)  
**Curso:** Bacharelado em Engenharia de Software  
**Disciplina:** Ciência de Dados  
**Professora:** Heloisa Guimarães  
**Trabalho:** Consultoria de Dados para o E-Commerce Brasileiro  
**Projeto:** Análise de E-commerce e Logística — Dataset Olist  
**Frente:** 4 — Painel em Streamlit e Comunicação dos Resultados

---

### **[LINK DO PROJETO, Clique aqui!!](https://painellogistico-frente4.streamlit.app/)** ←
---

## Sobre o Projeto

Este repositório contém o painel interativo desenvolvido pela **Frente 4** do Trabalho Final da disciplina de Ciência de Dados. O projeto utiliza o **Olist Brazilian E-Commerce Dataset**, disponibilizado no Kaggle, para investigar problemas relacionados à logística de entregas.

A aplicação foi desenvolvida em Streamlit e utiliza os dados previamente tratados, transformados e disponibilizados pelo pipeline de pré-processamento da Frente 3.

O foco desta etapa é transformar os resultados das análises em informações acessíveis para gestores, por meio de indicadores, visualizações interativas e recomendações fundamentadas nos dados.

## Objetivo principal

Investigar os atrasos nas entregas do e-commerce da Olist e identificar onde está o principal gargalo da cadeia logística.

---

## Briefing recebido — Diretoria de Logística

> "Os clientes reclamam muito de atraso e cada área joga a culpa na outra. Os vendedores dizem que a transportadora demora; a transportadora diz que recebe os pacotes tarde. Preciso saber onde está o problema de verdade antes da próxima reunião com os parceiros."

Com base nesse cenário, o painel foi estruturado para responder às três perguntas apresentadas pela Diretoria de Logística.

### Perguntas de negócio

1. **Onde está o atraso?** No despacho do pedido pelo vendedor ou no transporte até o cliente?
2. **Quais estados mais sofrem com atrasos de entrega?**
3. **Se a empresa pudesse atacar apenas um ponto da cadeia de entrega em uma região, qual deveria ser e por quê?**

As respostas são apresentadas por meio de indicadores e gráficos que permitem compreender os problemas logísticos e identificar oportunidades de melhoria.

---

## Estrutura do Projeto

A aplicação foi organizada em uma arquitetura modular, separando a página inicial, as páginas de análise e as funções compartilhadas.

```text
├── app.py
│
├── utils.py
│
├── tabela_analitica.csv
│
├── requirements.txt
│
└── pages/
    ├── 1_Onde_esta_o_atraso.py
    ├── 2_Atrasos_por_estado.py
    └── 3_Recomendacao.py
```

| Arquivo | Responsabilidade |
|---|---|
| `app.py` | Página inicial, apresentação do projeto e indicadores gerais (KPIs). |
| `utils.py` | Funções compartilhadas, filtros, validações e agregações dos dados. |
| `tabela_analitica.csv` | Base analítica final, produzida pelo pipeline da Frente 3. |
| `requirements.txt` | Relação das dependências necessárias para executar o projeto. |
| `pages/` | Páginas individuais correspondentes às três perguntas do briefing. |

**Observação:** O arquivo `tabela_analitica.csv` deve ser extraído do pacote disponibilizado pela Frente 3 e colocado na raiz do projeto, no mesmo diretório do `app.py`.

---

## Organização das Análises

O painel foi dividido em quatro áreas de navegação:

### Home — Visão Geral

Apresenta a contextualização do problema, os principais indicadores logísticos e uma visão geral das análises realizadas.

### 1. Onde está o atraso?

Investiga a origem dos atrasos na cadeia logística, comparando o tempo de despacho dos vendedores com o tempo de transporte até os clientes.

A análise permite identificar se o principal problema está na postagem tardia dos pedidos ou na etapa de entrega.

### 2. Atrasos por Estado

Apresenta um comparativo dos atrasos entre os estados brasileiros, identificando as regiões com maiores problemas de desempenho nas entregas.

O objetivo é localizar os pontos geográficos que demandam maior atenção da operação logística.

### 3. Recomendações

Apresenta recomendações estratégicas com base nos resultados das análises anteriores.

A proposta é identificar qual etapa da cadeia logística deve receber prioridade de intervenção em cada região analisada.



## Como Executar o Projeto

Para executar o painel localmente, recomenda-se utilizar um ambiente virtual Python, evitando conflitos entre dependências.

### 1. Clone o repositório

```bash
git clone <URL_DO_REPOSITORIO>
cd <NOME_DO_REPOSITORIO>
```

### 2. Crie e ative o ambiente virtual

**Linux / macOS:**

```bash
python -m venv venv
source venv/bin/activate
```

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Verifique a presença da base analítica

Certifique-se de que o arquivo `tabela_analitica.csv` esteja na raiz do projeto, junto ao `app.py`.

### 5. Execute o Streamlit

```bash
streamlit run app.py
```

Após a inicialização, o Streamlit disponibilizará o endereço local para acessar o painel pelo navegador.

---

## 🌐 Tecnologias Utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Linguagem principal do projeto. |
| Streamlit | Desenvolvimento do painel interativo. |
| Pandas | Manipulação, agregação e análise dos dados. |
| Plotly | Construção de gráficos e visualizações interativas. |

---

## 📚 Base de Dados

**Olist Brazilian E-Commerce Dataset**

A base utilizada neste trabalho foi disponibilizada pela Olist no Kaggle e contém informações sobre pedidos, produtos, vendedores, clientes e operações de comércio eletrônico.

**Datasets obrigatórios definidos pela professora:**

- `olist_orders_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_products_dataset.csv`

**Datasets complementares sugeridos para o Briefing 1:**

- `olist_customers_dataset.csv`
- `olist_sellers_dataset.csv`

**Fonte:** [Olist Brazilian E-Commerce Dataset — Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

---




## Informações Acadêmicas

**Centro Universitário Santo Agostinho — UNIFSA**

- Curso: Bacharelado em Engenharia de Software.
- Disciplina: Ciência de Dados.
- Professora: Heloisa Guimarães.
- Dataset: Olist Brazilian E-Commerce Dataset.
- Frente desenvolvida: Frente 4 — Painel em Streamlit e Comunicação dos Resultados.

---

<p align="center">
  Desenvolvido como parte do Trabalho Final da disciplina de Ciência de Dados.
  <br>
  <strong>UNIFSA — 2026.2</strong>
</p>