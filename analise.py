import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pandas.api.types import CategoricalDtype
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv('dados.csv', skipinitialspace=True)

# Mostrar os nomes das colunas para garantir que 'member_casual' está presente
print(df.columns)


#----------------------Conversão e Criação de Novas Colunas-------------------------------

#Conversão das colunas para o tipo datetime
df['started_at'] = pd.to_datetime(df['started_at'])
df['ended_at'] = pd.to_datetime(df['ended_at'])

#Criação da coluna de duração da viagem em minutos
df['ride_length'] = (df['ended_at'] - df['started_at']).dt.total_seconds() / 60

#Criação da coluna de qual o dia da semana foi a viagem
df['day_of_week'] = df['started_at'].dt.day_name()

#----------------------Quantitativo de dados ausentes, duplicados e invalidos-----------------------

print(f"Iniciamente temos {df.isnull().sum().sum()} valores ausentes.\n Sendo start_station_name e start_station_id: 22.852 valores ausentes.\n E end_station_name e end_station_id: 24.073 valores ausentes.")

# Filtrar dados com ride_length negativa (caso exista)
invalid_ride_length = df[df['ride_length'] < 0]
print(f"Número de viagens inválidas (ride_length negativa): {len(invalid_ride_length)}")

# Filtrar dados sem coordenadas válidas
invalid_coordinates = df[(df['start_lat'].isnull()) | (df['start_lng'].isnull()) | 
                         (df['end_lat'].isnull()) | (df['end_lng'].isnull())]
print(f"Número de viagens com coordenadas inválidas: {len(invalid_coordinates)}")

print(f"Número de linhas duplicadas {df.duplicated().sum()}")

#------------------------Tratando os dados ausentes--------------------------------

# Tratamento dos nomes e IDs das estações
df['start_station_name'].fillna('Unknown', inplace=True)
df['start_station_id'].fillna('Unknown', inplace=True)
df['end_station_name'].fillna('Unknown', inplace=True)
df['end_station_id'].fillna('Unknown', inplace=True)

# Remover linhas com valores ausentes em end_lat e end_lng
df.dropna(subset=['end_lat', 'end_lng'], inplace=True)

# Verificar o número total de valores ausentes após a limpeza
valores_ausentes_restantes = df.isnull().sum().sum()
print(f"Após a limpeza, temos {valores_ausentes_restantes} valores ausentes restantes.")

#--------------------------Começo das Análises-------------------------------

#--------------------------Analisando Duração Média das Viagens por Tipo de Usuário-------------------------------

# Agrupar os dados pelo tipo de usuário (casual vs. member) e calcular a duração média das viagens
duracao_media_por_grupo = df.groupby('member_casual')['ride_length'].mean()

# Exibir o resultado
print(duracao_media_por_grupo)

#--------------------------Analisando Dias da Semana Mais Populares-------------------------------

# Definindo a ordem correta dos dias da semana
dias_semana_tipo = CategoricalDtype(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'], ordered=True)
df['day_of_week'] = df['day_of_week'].astype(dias_semana_tipo)

# Agrupar os dados por tipo de usuário e dia da semana, e contar o número de viagens
dias_populares = df.groupby(['member_casual', 'day_of_week'])['ride_id'].count().reset_index()

# Renomear a coluna para facilitar a leitura
dias_populares.rename(columns={'ride_id': 'total_viagens'}, inplace=True)

# Exibir o resultado
print(dias_populares)

#--------------------------Analisando Horários Mais Comuns das Viagens-------------------------------

# Criar uma nova coluna 'hour' que armazena somente a hora do dia em que a viagem começou
df['hour'] = df['started_at'].dt.hour

# Agrupar os dados por tipo de usuário e horário da viagem, contando o número de viagens
horarios_populares = df.groupby(['member_casual', 'hour'])['ride_id'].count().reset_index()

# Renomear a coluna para facilitar a leitura
horarios_populares.rename(columns={'ride_id': 'total_viagens'}, inplace=True)

# Exibir o resultado
print(horarios_populares)

#--------------------------Analisando Estações Mais Populares-------------------------------

# Agrupar os dados por tipo de usuário e nome da estação de partida, contando o número de viagens
estacoes_populares_inicio = df.groupby(['member_casual', 'start_station_name'])['ride_id'].count().reset_index()
estacoes_populares_inicio.rename(columns={'ride_id': 'total_viagens'}, inplace=True)

# Agrupar os dados por tipo de usuário e nome da estação de chegada, contando o número de viagens
estacoes_populares_fim = df.groupby(['member_casual', 'end_station_name'])['ride_id'].count().reset_index()
estacoes_populares_fim.rename(columns={'ride_id': 'total_viagens'}, inplace=True)

# Exibir os resultados
print("Estações mais populares de partida:")
print(estacoes_populares_inicio)

print("\nEstações mais populares de chegada:")
print(estacoes_populares_fim)

#--------------------------Analisando Tipo de Bicicleta Mais Usado-------------------------------

# Agrupar os dados por tipo de usuário e tipo de bicicleta, contando o número de viagens
tipos_bicicleta = df.groupby(['member_casual', 'rideable_type'])['ride_id'].count().reset_index()

# Renomear a coluna para facilitar a leitura
tipos_bicicleta.rename(columns={'ride_id': 'total_viagens'}, inplace=True)

# Ordenar pela quantidade de viagens em ordem decrescente
tipos_bicicleta = tipos_bicicleta.sort_values(by='total_viagens', ascending=False)

# Exibir o resultado
print(tipos_bicicleta)

#--------------------------Analisando Custo-Benefício-------------------------------

# Agrupar os dados por tipo de usuário e calcular a duração total das viagens (em horas)
custo_beneficio = df.groupby('member_casual')['ride_length'].sum().reset_index()

# Converter os minutos totais para horas
custo_beneficio['ride_length_hours'] = custo_beneficio['ride_length'] / 60

# Renomear as colunas para facilitar a leitura
custo_beneficio.rename(columns={'ride_length': 'total_minutos'}, inplace=True)

# Exibir o resultado
print(custo_beneficio)

#--------------------------Duração Média das Viagens-------------------------------

duracao_media_por_grupo = df.groupby('member_casual')['ride_length'].mean().reset_index()
plt.figure(figsize=(8, 5))
plt.bar(duracao_media_por_grupo['member_casual'], duracao_media_por_grupo['ride_length'], color=['skyblue', 'orange'])
plt.title('Duração Média das Viagens (Usuários Casuais vs. Membros Anuais)')
plt.xlabel('Tipo de Usuário')
plt.ylabel('Duração Média da Viagem (minutos)')
plt.savefig('duracao_media_das_viagens.png', dpi=300, bbox_inches='tight')
plt.show()


#--------------------------Dias da Semana Mais Populares-------------------------------

dias_semana_tipo = CategoricalDtype(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'], ordered=True)
df['day_of_week'] = df['day_of_week'].astype(dias_semana_tipo)
dias_populares = df.groupby(['member_casual', 'day_of_week'])['ride_id'].count().reset_index()

casual = dias_populares[dias_populares['member_casual'] == 'casual']
member = dias_populares[dias_populares['member_casual'] == 'member']

bar_width = 0.4
dias = np.arange(len(casual['day_of_week']))

plt.figure(figsize=(12, 6))
plt.bar(dias - bar_width/2, casual['ride_id'], width=bar_width, color='orange', label='Usuários Casuais')
plt.bar(dias + bar_width/2, member['ride_id'], width=bar_width, color='skyblue', label='Membros Anuais')
plt.title('Dias da Semana Mais Populares - Usuários Casuais vs. Membros Anuais')
plt.xlabel('Dia da Semana')
plt.ylabel('Total de Viagens')
plt.xticks(dias, casual['day_of_week'], rotation=45)
plt.legend()
plt.savefig('dias_populares.png', dpi=300, bbox_inches='tight')
plt.show()


#--------------------------Horários Mais Comuns das Viagens-------------------------------

df['hour'] = df['started_at'].dt.hour
horarios_populares = df.groupby(['member_casual', 'hour'])['ride_id'].count().reset_index()

casual = horarios_populares[horarios_populares['member_casual'] == 'casual']
member = horarios_populares[horarios_populares['member_casual'] == 'member']

plt.figure(figsize=(12, 6))
plt.plot(casual['hour'], casual['ride_id'], label='Usuários Casuais', color='orange', marker='o')
plt.plot(member['hour'], member['ride_id'], label='Membros Anuais', color='skyblue', marker='o')
plt.title('Horários Mais Comuns das Viagens - Usuários Casuais vs. Membros Anuais')
plt.xlabel('Hora do Dia')
plt.ylabel('Total de Viagens')
plt.xticks(range(0, 24))
plt.legend()
plt.grid(True)
plt.savefig('horarios_mais_comuns.png', dpi=300, bbox_inches='tight')
plt.show()


#--------------------------Estações Mais Populares-------------------------------

# Agrupar por tipo de usuário e estação de partida
estacoes_populares_inicio = df.groupby(['member_casual', 'start_station_name'])['ride_id'].count().reset_index()
estacoes_populares_inicio.rename(columns={'ride_id': 'total_viagens'}, inplace=True)

# Filtrar Top 10 de cada tipo de usuário
estacoes_casual_inicio = estacoes_populares_inicio[estacoes_populares_inicio['member_casual'] == 'casual'].nlargest(10, 'total_viagens')
estacoes_member_inicio = estacoes_populares_inicio[estacoes_populares_inicio['member_casual'] == 'member'].nlargest(10, 'total_viagens')

plt.figure(figsize=(12, 6))
plt.bar(estacoes_casual_inicio['start_station_name'], estacoes_casual_inicio['total_viagens'], color='orange', label='Usuários Casuais')
plt.bar(estacoes_member_inicio['start_station_name'], estacoes_member_inicio['total_viagens'], color='skyblue', alpha=0.7, label='Membros Anuais')
plt.title('Top 10 Estações Mais Populares de Partida')
plt.xlabel('Estação')
plt.ylabel('Total de Viagens')
plt.xticks(rotation=90)
plt.legend()
plt.savefig('estacoes_partida_populares.png', dpi=300, bbox_inches='tight')
plt.show()


#--------------------------Tipo de Bicicleta Mais Usado-------------------------------

tipos_bicicleta = df.groupby(['member_casual', 'rideable_type'])['ride_id'].count().reset_index()

casual_bikes = tipos_bicicleta[tipos_bicicleta['member_casual'] == 'casual']
member_bikes = tipos_bicicleta[tipos_bicicleta['member_casual'] == 'member']

plt.figure(figsize=(10, 6))
plt.bar(casual_bikes['rideable_type'], casual_bikes['ride_id'], color='orange', label='Usuários Casuais')
plt.bar(member_bikes['rideable_type'], member_bikes['ride_id'], color='skyblue', alpha=0.7, label='Membros Anuais')
plt.title('Tipo de Bicicleta Mais Usado - Usuários Casuais vs. Membros Anuais')
plt.xlabel('Tipo de Bicicleta')
plt.ylabel('Total de Viagens')
plt.legend()
plt.savefig('tipos_de_bicicleta.png', dpi=300, bbox_inches='tight')
plt.show()


#--------------------------Custo-Benefício-------------------------------

custo_beneficio = df.groupby('member_casual')['ride_length'].sum().reset_index()
custo_beneficio['ride_length_hours'] = custo_beneficio['ride_length'] / 60

plt.figure(figsize=(8, 5))
plt.bar(custo_beneficio['member_casual'], custo_beneficio['ride_length_hours'], color=['orange', 'skyblue'])
plt.title('Custo-Benefício - Tempo Total de Uso (Em Horas)')
plt.xlabel('Tipo de Usuário')
plt.ylabel('Tempo Total de Uso (Horas)')
plt.savefig('custo_beneficio.png', dpi=300, bbox_inches='tight')
plt.show()