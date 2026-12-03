from sqlmodel import Session, select

from .models import Card, Deck

SAMPLE_WORDS = [
    ("bonjour", "bom dia; olá", "Bonjour, comment ça va ?"),
    ("merci", "obrigado; obrigada", "Merci beaucoup !"),
    ("le chat", "gato", "Le chat dort sur le canapé."),
    ("la maison", "casa", "La maison est grande."),
    ("le pain", "pão", "J'achète du pain."),
    ("l'eau", "água", "Je bois de l'eau."),
    ("le livre", "livro", "Je lis un livre."),
    ("la voiture", "carro", "La voiture est rouge."),
    ("aujourd'hui", "hoje", "Aujourd'hui, il fait beau."),
    ("demain", "amanhã", "À demain !"),
    ("manger", "comer", "Nous allons manger."),
    ("parler", "falar", "Je parle français."),
    ("toujours", "sempre", "Il est toujours en retard."),
    ("peut-être", "talvez", "Peut-être demain."),
    ("la plage", "praia", "On va à la plage ?"),
]


def seed_if_empty(session: Session) -> None:
    if session.exec(select(Deck)).first() is not None:
        return
    deck = Deck(name="Francês básico")
    session.add(deck)
    session.commit()
    session.refresh(deck)
    for front, back, example in SAMPLE_WORDS:
        session.add(Card(deck_id=deck.id, front=front, back=back, example=example))
    session.commit()
