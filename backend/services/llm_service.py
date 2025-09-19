import os
import asyncio
import logging
from typing import List
from emergentintegrations.llm.chat import LlmChat, UserMessage
from models.situation import ResponseOption

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self):
        self.api_key = os.environ.get('EMERGENT_LLM_KEY')
        
    async def generate_enhanced_responses(self, situation: str) -> List[ResponseOption]:
        """Generate AI-enhanced corporate responses for workplace situations"""
        try:
            # Create a unique session for this request
            session_id = f"corporate_translator_{id(situation)}"
            
            # Initialize LLM chat
            chat = LlmChat(
                api_key=self.api_key,
                session_id=session_id,
                system_message="""Você é um especialista em comunicação corporativa brasileira. 
                Sua função é criar respostas diplomáticas e profissionais para situações de trabalho.
                
                REGRAS IMPORTANTES:
                1. Sempre responda em português brasileiro
                2. Use linguagem formal mas não excessivamente pomposa
                3. Mantenha tom respeitoso e construtivo
                4. Evite confronto direto
                5. Foque em soluções e alinhamentos
                6. Use expressões corporativas apropriadas
                
                Retorne EXATAMENTE 3 opções de resposta diferentes:
                - Uma diplomática (foco em esclarecer)
                - Uma de alinhamento (foco em expectativas)  
                - Uma assertiva (mais direta mas respeitosa)"""
            ).with_model("openai", "gpt-4o")
            
            # Create user message
            user_message = UserMessage(
                text=f"""Situação de trabalho: "{situation}"

Por favor, gere 3 respostas corporativas profissionais para esta situação:

1. DIPLOMÁTICA - Foca em esclarecimentos para evitar mal-entendidos
2. ALINHAMENTO - Busca alinhar expectativas para resolução justa
3. ASSERTIVA - Mais direta mas mantendo respeito profissional

Formato de resposta (retorne apenas as 3 frases, uma por linha, precedidas por 1., 2., 3.):
1. [resposta diplomática]
2. [resposta de alinhamento]  
3. [resposta assertiva]"""
            )
            
            # Send message and get response
            response = await chat.send_message(user_message)
            
            # Parse the response
            responses = self._parse_ai_responses(response)
            return responses
            
        except Exception as e:
            logger.error(f"Error generating AI responses: {str(e)}")
            # Return empty list if AI fails - fallback to standard responses
            return []
    
    def _parse_ai_responses(self, ai_response: str) -> List[ResponseOption]:
        """Parse AI response into structured format"""
        try:
            lines = [line.strip() for line in ai_response.strip().split('\n') if line.strip()]
            responses = []
            
            for i, line in enumerate(lines):
                if line.startswith(f"{i+1}."):
                    text = line[2:].strip()
                    
                    if i == 0:
                        response_type = "Diplomática"
                        description = "Abordagem diplomática focada em esclarecimentos"
                    elif i == 1:
                        response_type = "Alinhamento"
                        description = "Busca alinhar expectativas para resolução justa"
                    else:
                        response_type = "Assertiva"
                        description = "Abordagem mais direta mantendo respeito profissional"
                    
                    responses.append(ResponseOption(
                        type=response_type,
                        description=description,
                        text=text,
                        category="ai_enhanced"
                    ))
            
            return responses[:3]  # Ensure max 3 responses
            
        except Exception as e:
            logger.error(f"Error parsing AI responses: {str(e)}")
            return []

    def get_standard_responses(self) -> List[ResponseOption]:
        """Get the standard responses from the PDF"""
        return [
            ResponseOption(
                type="Esclarecimento",
                description="Foca em esclarecer pontos para evitar mal-entendidos",
                text="Entendo sua colocação, mas acredito que seja importante esclarecermos esse ponto para evitar mal-entendidos.",
                category="standard"
            ),
            ResponseOption(
                type="Alinhamento",
                description="Busca alinhar expectativas para uma resolução justa",
                text="Concordo parcialmente, mas gostaria de alinhar expectativas para que possamos avançar de forma justa e respeitosa.",
                category="standard"
            )
        ]