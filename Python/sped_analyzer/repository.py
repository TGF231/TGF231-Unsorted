"""repository.py — Persistência de registros SPED customizados.

Hoje a aplicação carrega os leiautes embutidos em layouts/*.json. Este
repositório é o ponto de extensão para o requisito de persistência: no
futuro, uma tela "Adicionar novo registro" grava a definição aqui, e ela
é recarregada automaticamente nas próximas sessões — sem precisar tocar
no motor de parsing (parser.py) nem nos JSONs de leiaute embutidos.

Guardado em JSON por ser suficiente para o volume e o padrão de acesso
deste caso (config local, escrita pouco frequente, sem concorrência
multiusuário). Se no futuro isso crescer para precisar de consultas
relacionais ou acesso concorrente, trocar para SQLite é direto, pois o
restante da aplicação só conhece os métodos públicos desta classe.
"""
import json
from pathlib import Path


class RegistroRepository:
    VERSAO_SCHEMA = 1

    def __init__(self, caminho_config: Path):
        self.caminho_config = Path(caminho_config)
        self._dados = self._carregar()

    def _carregar(self):
        if self.caminho_config.exists():
            with open(self.caminho_config, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"versao": self.VERSAO_SCHEMA, "registros_customizados": {}}

    def listar(self):
        """Retorna {codigo: {campos, pai, chave_agrupamento}} de tudo que
        foi customizado pelo usuário (não inclui os registros embutidos)."""
        return dict(self._dados.get("registros_customizados", {}))

    def adicionar_registro(self, codigo, campos, pai=None, chave_agrupamento=None):
        self._dados.setdefault("registros_customizados", {})[codigo] = {
            "campos": list(campos),
            "pai": pai,
            "chave_agrupamento": list(chave_agrupamento or []),
        }
        self._salvar()

    def remover_registro(self, codigo):
        self._dados.get("registros_customizados", {}).pop(codigo, None)
        self._salvar()

    def _salvar(self):
        self.caminho_config.parent.mkdir(parents=True, exist_ok=True)
        with open(self.caminho_config, "w", encoding="utf-8") as f:
            json.dump(self._dados, f, ensure_ascii=False, indent=2)
