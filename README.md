# 🚲 Estudo de Caso Cyclistic - Análise de Comportamento de Usuários

![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![Pandas](https://img.shields.io/badge/Pandas-2.2.0%2B-orange)
![Matplotlib](https://img.shields.io/badge/Matplotlib-3.8.0-red)

> **Projeto desenvolvido como parte da conclusão do curso de Análise de Dados da Coursera.**  
> Analisamos dados reais de viagens de bicicleta para entender o comportamento de diferentes perfis de usuários e propor estratégias para aumentar a conversão de usuários casuais em membros anuais.

---

## 🎯 Objetivo do Projeto

- Identificar diferenças de uso entre usuários casuais e membros anuais.
- Gerar insights para estratégias de marketing digital.
- Apoiar a conversão de usuários casuais em membros anuais.

---

## 🗂️ Estrutura do Projeto

```
📁 projeto-cyclistic
├── 📄 Estudo de Caso Coursera.pdf         # Documentação completa do projeto
├── 📄 analise.py                          # Script principal de análise
├── 📄 dados.csv                           # Base de dados limpa e consolidada
├── 📄 base_de_dados.csv                   # Base de dados original (caso necessário)
├── 📄 custo_beneficio.png                 # Gráfico de tempo total de uso por tipo de usuário
├── 📄 dias_populares.png                  # Gráfico de viagens por dia da semana
├── 📄 duracao_media_das_viagens.png       # Gráfico da duração média das viagens
├── 📄 estacoes_partida_populares.png      # Gráfico das estações mais populares
├── 📄 horarios_mais_comuns.png            # Gráfico de horários mais comuns
├── 📄 tipos_de_bicicleta.png              # Gráfico de tipos de bicicletas usadas
└── 📄 README.md                           # Documentação do projeto
```

---

## 🚀 Tecnologias Utilizadas

- **Python 3.12+**  
- **Pandas** – Manipulação e análise de dados  
- **Matplotlib** – Geração de gráficos  
- **Jupyter Notebook / VSCode** – Ambiente de desenvolvimento  

---

## 📊 Análises Realizadas

### 1. 📈 Duração Média das Viagens
Usuários casuais fazem viagens mais longas, mas menos frequentes. Já os membros usam com mais constância, mas com menor tempo de uso médio.

### 2. 📅 Dias da Semana Mais Populares
Membros utilizam mais durante a semana (especialmente terça a quinta), indicando uso para deslocamentos. Casuais aparecem mais em menor volume e de forma distribuída.

### 3. ⏰ Horários Mais Comuns
Membros anuais têm picos de uso às 8h e 17h (provavelmente trabalho). Casuais usam mais entre 12h e 17h.

### 4. 🚲 Tipo de Bicicleta Mais Usado
Tanto membros quanto casuais preferem bicicletas elétricas. Classic bikes vêm em segundo lugar.

### 5. 🗺️ Estações Mais Populares
Estações centrais aparecem no topo para ambos os grupos. O termo “Unknown” aparece com destaque, indicando possíveis falhas na coleta dos dados de estação.

### 6. ⌛ Custo-Benefício (Tempo Total de Uso)
Membros anuais acumulam muito mais horas de uso, mostrando que o plano é vantajoso para quem utiliza com frequência.

---

## 📌 Resultados e Conclusões

- Usuários casuais tendem a usar as bicicletas por mais tempo, mas com menor frequência.
- Membros fazem viagens mais curtas e frequentes, normalmente durante a semana e em horários de pico.
- A conversão de casuais pode ser estimulada com foco em:
  - Promoções para quem usa em horários de pico.
  - Informações sobre economia e vantagens para quem utiliza mais de 4x/mês.
  - Campanhas em regiões próximas às estações mais utilizadas.

---

## 📥 Como Executar o Projeto

1. Clone o repositório:
```bash
git clone https://github.com/seu-usuario/projeto-cyclistic.git
```

2. Instale as dependências:
```bash
pip install pandas matplotlib
```

3. Execute o script:
```bash
python analise.py
```

---

## 👤 Autor

**Marco Galvão**  
[LinkedIn](https://www.linkedin.com/in/marcoagalvao/)  
Projeto desenvolvido para o curso *Google Data Analytics* – Coursera.

---
