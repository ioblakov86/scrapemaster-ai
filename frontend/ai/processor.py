import os
import openai
import json
import logging
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)

class AIProcessor:
    def __init__(self):
        self.client = openai.AsyncOpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    async def extract_announcement_info(self, raw_text: str) -> Dict[str, Any]:
        """
        Extract product, price, and type from raw announcement text using AI
        """
        prompt = f"""Extract from the text: 1. Product, 2. Price, 3. Type (Buy/Sell). Return strictly JSON.
        
        Text: {raw_text}
        
        Respond with only a valid JSON object in this format:
        {{
            "product": "extracted product name",
            "price": "extracted price",
            "type": "BUY or SELL",
            "contacts": "contact information if available"
        }}
        """
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=500,
                response_format={"type": "json_object"}
            )
            
            # Parse the AI response
            ai_response = response.choices[0].message.content
            
            # Parse JSON response
            try:
                data = json.loads(ai_response)
                
                # Validate required fields
                required_fields = ["product", "price", "type"]
                for field in required_fields:
                    if field not in data:
                        data[field] = "N/A"
                
                return data
            except json.JSONDecodeError as e:
                logging.error(f"Error decoding JSON response: {e}")
                return {
                    "product": "Could not parse",
                    "price": "Could not parse", 
                    "type": "Could not parse",
                    "contacts": "Could not parse",
                    "raw_response": ai_response
                }
                
        except Exception as e:
            logging.error(f"Error processing with AI: {e}")
            return {
                "error": str(e),
                "product": "Error processing",
                "price": "Error processing",
                "type": "Error processing",
                "contacts": "Error processing"
            }

# Singleton instance
ai_processor = AIProcessor()

async def process_announcement(raw_text: str) -> Dict[str, Any]:
    """
    Process an announcement text with AI and return structured data
    """
    return await ai_processor.extract_announcement_info(raw_text)