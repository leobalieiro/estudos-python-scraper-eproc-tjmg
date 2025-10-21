
# Use uma imagem base Python oficial
FROM python:3.9-slim-buster

# Define o diretório de trabalho dentro do contêiner
WORKDIR /app

# Instala as dependências
RUN pip install requests beautifulsoup4

# Copia o código da sua aplicação para o diretório de trabalho
COPY scraper.py .

# Comando para executar a aplicação
CMD ["python", "scraper.py"]

# Comando que mantém o container rodando
# CMD ["sleep", "infinity"]

