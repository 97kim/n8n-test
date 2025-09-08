import os
from datetime import datetime

from email_validator import validate_email, EmailNotValidError
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app)

# 데이터베이스 설정
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "your-secret-key-here")

db = SQLAlchemy(app)


# 사용자 모델
class User(db.Model):
    """사용자 모델 클래스"""

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<User {self.username}>"


# 데이터베이스 테이블 생성
with app.app_context():
    db.create_all()


@app.route("/")
def home():
    """홈페이지 - 서버 상태 및 사용 가능한 엔드포인트 정보 반환"""
    return jsonify(
        {
            "message": "Flask 백엔드 서버가 정상적으로 실행 중입니다!",
            "endpoints": {
                "회원가입": "POST /register",
                "로그인": "POST /login",
                "사용자 목록": "GET /users",
            },
        }
    )


@app.route("/register", methods=["POST"])
def register():
    """새로운 사용자 회원가입 처리"""
    try:
        data = request.get_json()

        # 필수 필드 검증
        if not data:
            return jsonify({"error": "요청 데이터가 없습니다."}), 400

        username = data.get("username")
        email = data.get("email")
        password = data.get("password")

        if not username or not email or not password:
            return jsonify({"error": "사용자명, 이메일, 비밀번호는 필수입니다."}), 400

        # 이메일 형식 검증
        try:
            validate_email(email)
        except EmailNotValidError:
            return jsonify({"error": "유효하지 않은 이메일 형식입니다."}), 400

        # 사용자명 길이 검증
        if len(username) < 3 or len(username) > 20:
            return jsonify({"error": "사용자명은 3-20자 사이여야 합니다."}), 400

        # 비밀번호 길이 검증
        if len(password) < 6:
            return jsonify({"error": "비밀번호는 최소 6자 이상이어야 합니다."}), 400

        # 중복 사용자명 검증
        if User.query.filter_by(username=username).first():
            return jsonify({"error": "이미 존재하는 사용자명입니다."}), 409

        # 중복 이메일 검증
        if User.query.filter_by(email=email).first():
            return jsonify({"error": "이미 존재하는 이메일입니다."}), 409

        # 비밀번호 해시화
        password_hash = generate_password_hash(password)

        # 새 사용자 생성
        new_user = User(username=username, email=email, password_hash=password_hash)

        db.session.add(new_user)
        db.session.commit()

        return (
            jsonify(
                {
                    "message": "회원가입이 성공적으로 완료되었습니다!",
                    "user": {
                        "id": new_user.id,
                        "username": new_user.username,
                        "email": new_user.email,
                        "created_at": new_user.created_at.isoformat(),
                    },
                }
            ),
            201,
        )

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"서버 오류가 발생했습니다: {str(e)}"}), 500


@app.route("/users", methods=["GET"])
def get_users():
    """등록된 모든 사용자 목록 조회"""
    try:
        users = User.query.all()
        users_list = []

        for user in users:
            users_list.append(
                {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "created_at": user.created_at.isoformat(),
                }
            )

        return jsonify({"users": users_list, "total": len(users_list)})

    except Exception as e:
        return jsonify({"error": f"서버 오류가 발생했습니다: {str(e)}"}), 500


@app.route("/login", methods=["POST"])
def login():
    """사용자 로그인 처리"""
    try:
        data = request.get_json()

        if not data:
            return jsonify({"error": "요청 데이터가 없습니다."}), 400

        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return jsonify({"error": "사용자명과 비밀번호는 필수입니다."}), 400

        # 사용자 찾기
        user = User.query.filter_by(username=username).first()

        if not user or not check_password_hash(user.password_hash, password):
            return jsonify({"error": "잘못된 사용자명 또는 비밀번호입니다."}), 401

        return jsonify(
            {
                "message": "로그인이 성공했습니다!",
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "created_at": user.created_at.isoformat(),
                },
            }
        )

    except Exception as e:
        return jsonify({"error": f"서버 오류가 발생했습니다: {str(e)}"}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
