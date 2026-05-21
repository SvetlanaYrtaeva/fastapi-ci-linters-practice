FROM python:3.9-slim

WORKDIR /project

COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN chmod +x /project/start.sh

CMD ["/project/start.sh"]
