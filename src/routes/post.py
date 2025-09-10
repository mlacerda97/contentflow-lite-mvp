from flask import Blueprint, request, jsonify
from src.models.user import db
from src.models.post import Post
import os

# Try to import OpenAI, but handle gracefully if not available
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

post_bp = Blueprint('post', __name__)

@post_bp.route('/generate', methods=['POST'])
def generate_post():
    """Generate a social media post with caption and hashtags"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['theme', 'business_type', 'tone']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'error': f'Campo {field} é obrigatório'}), 400
        
        theme = data['theme']
        business_type = data['business_type']
        tone = data['tone']
        platform = data.get('platform', 'Instagram')
        
        # Generate caption using OpenAI
        caption_options = generate_captions(theme, business_type, tone, platform)
        
        # Generate hashtags for each caption
        posts_with_hashtags = []
        for caption in caption_options:
            hashtags = generate_hashtags(caption, business_type)
            posts_with_hashtags.append({
                'caption': caption,
                'hashtags': hashtags
            })
        
        return jsonify({
            'success': True,
            'posts': posts_with_hashtags
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@post_bp.route('/save', methods=['POST'])
def save_post():
    """Save a generated post to the database"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['theme', 'business_type', 'tone', 'caption', 'hashtags']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'error': f'Campo {field} é obrigatório'}), 400
        
        # Create new post
        post = Post(
            theme=data['theme'],
            business_type=data['business_type'],
            tone=data['tone'],
            caption=data['caption'],
            hashtags=data['hashtags'],
            platform=data.get('platform', 'Instagram')
        )
        
        db.session.add(post)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'post': post.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@post_bp.route('/history', methods=['GET'])
def get_history():
    """Get the history of generated posts"""
    try:
        posts = Post.query.order_by(Post.created_at.desc()).limit(50).all()
        return jsonify({
            'success': True,
            'posts': [post.to_dict() for post in posts]
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_captions(theme, business_type, tone, platform):
    """Generate multiple caption options using OpenAI"""
    if not OPENAI_AVAILABLE:
        # Fallback captions if OpenAI is not available
        return [
            f"Confira nosso {theme}! Perfeito para você que busca qualidade e excelência. 🌟",
            f"Novo {theme} disponível! Venha conhecer e se surpreender com nossa qualidade. ✨",
            f"Que tal experimentar nosso {theme}? Feito com carinho especialmente para você! 💖"
        ]
    
    try:
        client = openai.OpenAI()
        
        prompt = f"""
        Gere 3 opções de legendas para uma postagem de {platform} sobre o tema "{theme}" 
        para um negócio do tipo "{business_type}" com tom de voz "{tone}".
        
        As legendas devem ser:
        - Engajadoras e atrativas
        - Adequadas ao tom de voz solicitado
        - Específicas para o tipo de negócio
        - Entre 50 a 150 caracteres
        - Em português brasileiro
        
        Retorne apenas as 3 legendas, uma por linha, sem numeração ou formatação adicional.
        """
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.8
        )
        
        captions = response.choices[0].message.content.strip().split('\n')
        # Filter out empty lines and limit to 3 captions
        captions = [caption.strip() for caption in captions if caption.strip()][:3]
        
        return captions
        
    except Exception as e:
        # Fallback captions if OpenAI fails
        return [
            f"Confira nosso {theme}! Perfeito para você que busca qualidade e excelência. 🌟",
            f"Novo {theme} disponível! Venha conhecer e se surpreender com nossa qualidade. ✨",
            f"Que tal experimentar nosso {theme}? Feito com carinho especialmente para você! 💖"
        ]

def generate_hashtags(caption, business_type):
    """Generate relevant hashtags based on caption and business type"""
    if not OPENAI_AVAILABLE:
        # Fallback hashtags if OpenAI is not available
        business_hashtags = {
            'confeitaria': '#confeitaria #doces #bolos #artesanal #gourmet',
            'restaurante': '#restaurante #comida #gastronomia #delicioso #chef',
            'loja': '#loja #compras #moda #estilo #qualidade',
            'consultoria': '#consultoria #negócios #estratégia #sucesso #profissional'
        }
        
        # Try to find matching business type or use generic hashtags
        for key in business_hashtags:
            if key.lower() in business_type.lower():
                return business_hashtags[key]
        
        return '#negócios #qualidade #excelência #atendimento #cliente #sucesso'
    
    try:
        client = openai.OpenAI()
        
        prompt = f"""
        Com base na legenda "{caption}" e no tipo de negócio "{business_type}", 
        gere 8-12 hashtags relevantes em português brasileiro.
        
        As hashtags devem ser:
        - Populares e relevantes
        - Específicas para o tipo de negócio
        - Relacionadas ao conteúdo da legenda
        - Sem espaços (formato correto de hashtag)
        
        Retorne apenas as hashtags separadas por espaço, começando com #.
        """
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=150,
            temperature=0.7
        )
        
        hashtags = response.choices[0].message.content.strip()
        return hashtags
        
    except Exception as e:
        # Fallback hashtags if OpenAI fails
        business_hashtags = {
            'confeitaria': '#confeitaria #doces #bolos #artesanal #gourmet',
            'restaurante': '#restaurante #comida #gastronomia #delicioso #chef',
            'loja': '#loja #compras #moda #estilo #qualidade',
            'consultoria': '#consultoria #negócios #estratégia #sucesso #profissional'
        }
        
        # Try to find matching business type or use generic hashtags
        for key in business_hashtags:
            if key.lower() in business_type.lower():
                return business_hashtags[key]
        
        return '#negócios #qualidade #excelência #atendimento #cliente #sucesso'

