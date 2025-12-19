# Aproveitamento de Estudos: Redis + Solr 

Demonstração de uso de Redis para cache e Solr para busca elástica com dados do Cadastro Brasileiro de Ocupações (CBO).

## Arquitetura

- **PostgreSQL**: Banco de dados principal
- **Redis**: Cache em memória para otimização de tempo de resposta
- **Solr**: Motor de busca elástica para buscas por aproximação
- **Flask**: API REST em Python

### É preciso ter:
- Docker e Docker Compose

### Como fazer:

1. Clone o repositório:
```bash
git clone <seu-repositorio>
cd cbo-redis-solr-demo
