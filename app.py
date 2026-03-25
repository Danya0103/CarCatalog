from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cars.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)


# --- МОДЕЛІ (Структура таблиць) ---

class CarBrand(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    # Поле для 2-ї міграції
    country = db.Column(db.String(50))

    # Зв'язок: один бренд — багато моделей
    models = db.relationship('CarModel', backref='brand', lazy=True)


class CarModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    brand_id = db.Column(db.Integer, db.ForeignKey('car_brand.id'), nullable=False)
    # Поле для 3-ї міграції
    year = db.Column(db.Integer)


# --- МАРШРУТИ ---

@app.route('/')
def home():
    return "Сервер працює! Перейдіть на /seed щоб додати дані або на /view щоб подивитись їх."


# Маршрут для заповнення таблиць тестовими значеннями
@app.route('/seed')
def seed_data():
    # Видаляємо старі дані, щоб не було дублікатів
    db.session.query(CarModel).delete()
    db.session.query(CarBrand).delete()

    # Створюємо бренди
    toyota = CarBrand(name="Toyota", country="Japan")
    bmw = CarBrand(name="BMW", country="Germany")

    db.session.add_all([toyota, bmw])
    db.session.commit()  # Зберігаємо, щоб отримати ID брендів

    # Створюємо моделі, прив'язані до брендів через brand_id
    m1 = CarModel(name="Camry", year=2024, brand_id=toyota.id)
    m2 = CarModel(name="Corolla", year=2023, brand_id=toyota.id)
    m3 = CarModel(name="X5", year=2024, brand_id=bmw.id)

    db.session.add_all([m1, m2, m3])
    db.session.commit()

    return "Тестові дані успішно додані в базу!"


# Маршрут для читання і відображення брендів з моделями
@app.route('/view')
def view_data():
    brands = CarBrand.query.all()
    output = []

    for b in brands:
        brand_info = {
            'brand': b.name,
            'country': b.country,
            'models': [f"{m.name} ({m.year})" for m in b.models]
        }
        output.append(brand_info)

    return jsonify(output)


if __name__ == '__main__':
    app.run(debug=True)