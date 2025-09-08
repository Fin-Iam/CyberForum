import random
import string
import base64
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime, timedelta
import uuid
from models import CaptchaChallenge
from app import db

class CaptchaGenerator:
    def __init__(self):
        self.width = 200
        self.height = 80
        self.font_size = 32

    def generate_captcha(self):
        """Generate a new CAPTCHA challenge"""
        # Generate random challenge ID and solution
        challenge_id = str(uuid.uuid4())[:8]
        solution = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))

        # Create image
        image = Image.new('RGB', (self.width, self.height), color='white')
        draw = ImageDraw.Draw(image)

        # Try to use a basic font, fallback to default if not available
        try:
            font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', self.font_size)
        except:
            try:
                font = ImageFont.load_default()
            except:
                font = None

        # Draw text
        text_width = draw.textlength(solution, font=font) if font else len(solution) * 10
        text_height = self.font_size
        x = (self.width - text_width) // 2
        y = (self.height - text_height) // 2

        draw.text((x, y), solution, fill='black', font=font)

        # Add some noise lines
        for _ in range(5):
            x1 = random.randint(0, self.width)
            y1 = random.randint(0, self.height)
            x2 = random.randint(0, self.width)
            y2 = random.randint(0, self.height)
            draw.line([(x1, y1), (x2, y2)], fill='gray', width=1)

        # Convert to base64
        buffer = BytesIO()
        image.save(buffer, format='PNG')
        image_data = base64.b64encode(buffer.getvalue()).decode()

        # Save to database
        challenge = CaptchaChallenge(
            challenge_id=challenge_id,
            solution=solution
        )
        db.session.add(challenge)
        db.session.commit()

        return challenge_id, f"data:image/png;base64,{image_data}"

    def verify_captcha(self, challenge_id, user_solution):
        """Verify a CAPTCHA solution"""
        if not challenge_id or not user_solution:
            return False

        challenge = CaptchaChallenge.query.filter_by(
            challenge_id=challenge_id,
            is_solved=False
        ).first()

        if not challenge:
            return False

        # Check if expired (5 minutes)
        if datetime.now() - challenge.created_at > timedelta(minutes=5):
            db.session.delete(challenge)
            db.session.commit()
            return False

        # Check solution
        if challenge.solution.upper() == user_solution.upper():
            challenge.is_solved = True
            db.session.commit()
            return True

        return False

    def cleanup_expired_challenges(self):
        """Clean up expired CAPTCHA challenges"""
        expired_time = datetime.now() - timedelta(minutes=10)
        expired_challenges = CaptchaChallenge.query.filter(
            CaptchaChallenge.created_at < expired_time
        ).all()

        for challenge in expired_challenges:
            db.session.delete(challenge)

        db.session.commit()