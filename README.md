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

Usuários casuais realizam viagens mais longas do que os membros anuais.  
Isso pode indicar uso recreativo por parte dos casuais, enquanto os membros utilizam para deslocamentos rápidos no dia a dia.

![Duração Média das Viagens](duracao_media_das_viagens.png)

---

### 2. 📅 Dias da Semana Mais Populares

Membros utilizam mais durante os dias úteis (com destaque para quarta e quinta-feira), sugerindo deslocamento para o trabalho.  
Casuais se distribuem mais no final de semana, o que reforça o uso recreativo.

![Dias Populares](dias_populares.png)

---

### 3. ⏰ Horários Mais Comuns das Viagens

Membros têm picos de uso às 8h e 17h (horários típicos de ida e volta do trabalho).  
Casuais têm maior concentração no meio do dia e início da tarde.

![Horários Mais Comuns](horarios_mais_comuns.png)

---

### 4. 🚲 Tipo de Bicicleta Mais Usado

Bicicletas elétricas são preferidas por ambos os grupos, com destaque maior entre os membros.  
Classic bikes vêm em seguida.

![Tipos de Bicicleta](tipos_de_bicicleta.png)

---

### 5. 🗺️ Estações Mais Populares

As estações “Unknown” aparecem em destaque, indicando registros incompletos.  
Fora isso, as estações centrais da cidade são as mais utilizadas.

![Estações Populares](estacoes_partida_populares.png)

---

### 6. ⌛ Custo-Benefício (Tempo Total de Uso)

Membros acumulam muito mais horas de uso, confirmando que o plano anual é vantajoso para usuários frequentes.

![Custo Benefício](custo_beneficio.png)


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
