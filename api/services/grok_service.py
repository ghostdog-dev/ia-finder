"""
Service pour interagir avec l'API Grok (xAI)
Gère les appels au chatbot avec function calling pour la recherche d'outils IA uniquement
"""
import os
import json
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
from django.conf import settings
from xai_sdk import Client
from xai_sdk.chat import tool, tool_result, user, system
from ..models import AIFinderTool


# =============================================================================
# Pydantic Models pour Function Calls
# =============================================================================

class SearchIAToolsRequest(BaseModel):
    """Schéma pour la recherche d'outils IA"""
    query: str = Field(description="Terme de recherche pour trouver des outils IA dans la base de données")


# =============================================================================
# Fonctions outils
# =============================================================================

def search_ia_tools(query: str) -> Dict[str, Any]:
    """
    Recherche des outils IA dans la base de données selon une requête
    """
    from django.db.models import Q

    # Recherche dans name, description, content
    tools = AIFinderTool.objects.filter(
        is_published=True
    ).filter(
        Q(name__icontains=query) |
        Q(description__icontains=query) |
        Q(content__icontains=query)
    )[:10]  # Limiter à 10 résultats

    results = []
    for tool_obj in tools:
        results.append({
            "id": tool_obj.id,
            "name": tool_obj.name,
            "slug": tool_obj.slug,
            "description": tool_obj.description[:200] if tool_obj.description else "",  # Limiter la description
            "price": tool_obj.price,
            "url": tool_obj.url,
            "categories": [cat.name for cat in tool_obj.main_categories.all()],
        })

    return {
        "query": query,
        "count": len(results),
        "results": results
    }


# =============================================================================
# Service Grok
# =============================================================================

class GrokService:
    """Service pour gérer les interactions avec Grok pour la recherche d'outils IA"""

    def __init__(self):
        api_key = getattr(settings, 'XAI_API_KEY', '') or os.environ.get('XAI_API_KEY', '')
        if not api_key:
            raise ValueError("XAI_API_KEY n'est pas configurée")

        self.client = Client(api_key=api_key)

    def _get_system_prompt(self) -> str:
        """Prompt système pour la recherche d'outils IA"""
        return """Vous êtes un assistant spécialisé dans la recherche d'outils d'intelligence artificielle via IA Finder.

Votre rôle est d'aider les utilisateurs à :
- Trouver des outils IA pertinents selon leurs besoins
- Comparer différents outils IA
- Comprendre les fonctionnalités des outils
- Recommander des outils selon des critères spécifiques

IMPORTANT : Vous ne devez JAMAIS inventer ou recommander des outils qui ne sont pas présents dans la base de données.
Utilisez UNIQUEMENT la fonction search_ia_tools pour rechercher des outils.
Si aucun outil n'est trouvé en base, indiquez-le clairement à l'utilisateur au lieu de fabriquer une réponse.

Répondez toujours en français de manière claire et concise."""

    def _create_tools(self) -> List:
        """Crée les définitions d'outils pour Grok"""
        search_schema = SearchIAToolsRequest.model_json_schema()

        return [
            tool(
                name="search_ia_tools",
                description="Recherche des outils IA dans la base de données selon une requête. Utilisez cette fonction pour trouver des outils pertinents pour l'utilisateur.",
                parameters=search_schema,
            ),
        ]

    def chat(
        self,
        user_input: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Envoie un message au chatbot Grok et retourne la réponse

        Args:
            user_input: Message de l'utilisateur
            conversation_history: Historique de la conversation (optionnel)

        Returns:
            Dict avec la réponse du chatbot
        """
        try:
            # Créer le chat avec les outils
            chat = self.client.chat.create(
                model="grok-beta",
                tools=self._create_tools(),
                tool_choice="auto",
            )

            # Ajouter le prompt système
            system_prompt = self._get_system_prompt()
            chat.append(system(system_prompt))

            # Ajouter l'historique de conversation si fourni
            if conversation_history:
                for msg in conversation_history:
                    if msg.get("role") == "user":
                        chat.append(user(msg.get("content", "")))
                    # Messages assistant reconstruits par Grok, on les ignore

            # Ajouter le message utilisateur actuel
            chat.append(user(user_input))

            # Obtenir la réponse
            response = chat.sample()

            # Gérer les tool calls si présents
            if response.tool_calls:
                for tool_call in response.tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)

                    # Exécuter la fonction
                    if function_name == "search_ia_tools":
                        result = search_ia_tools(**function_args)
                    else:
                        result = {"error": f"Fonction {function_name} non reconnue"}

                    # Ajouter le résultat au chat
                    chat.append(tool_result(result, tool_call_id=tool_call.id))

                # Obtenir la réponse finale après les tool calls
                response = chat.sample()

            return {
                "content": response.content or "",
                "tool_calls": [
                    {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                    for tc in (response.tool_calls or [])
                ] if hasattr(response, 'tool_calls') and response.tool_calls else []
            }

        except Exception as e:
            return {
                "error": str(e),
                "content": f"Désolé, une erreur s'est produite : {str(e)}"
            }
