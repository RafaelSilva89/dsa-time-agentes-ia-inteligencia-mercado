# Estudo de Caso 1 - Deploy de Time de Agentes de IA Para Análise de Inteligência de Mercado

# Imports
from ddgs.ddgs import DDGS as _DDGS  
from ddgs.exceptions import DDGSException as DuckDuckGoSearchException  
from ddgs.exceptions import RatelimitException, TimeoutException  

# Backends 
_BACKENDS = {"api", "html", "lite"}


class DDGS(_DDGS):

    def __init__(self, headers=None, proxy=None, proxies=None, timeout=10, verify=True):
        super().__init__(proxy=proxy, timeout=timeout, verify=verify)

    @staticmethod
    def _ajusta(kwargs):
        if kwargs.get("backend") in _BACKENDS:
            kwargs["backend"] = "auto"
        if kwargs.get("region") == "wt-wt":  
            kwargs.pop("region")
        return kwargs

    @staticmethod
    def _sem_resultados(func, *args, **kwargs):
        try:
            return func(*args, **kwargs)
        except DuckDuckGoSearchException as e:
            if "No results" in str(e):
                return []
            raise

    def text(self, query=None, keywords=None, **kwargs):
        return self._sem_resultados(super().text, keywords or query, **self._ajusta(kwargs))

    def news(self, query=None, keywords=None, **kwargs):
        return self._sem_resultados(super().news, keywords or query, **self._ajusta(kwargs))

    def images(self, query=None, keywords=None, **kwargs):
        return self._sem_resultados(super().images, keywords or query, **self._ajusta(kwargs))
