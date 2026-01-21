import sqlite3
from flask import Flask, render_template
from flask import redirect, url_for
from flask import session
from flask import request
import os
import random
def get_question_after(qid):
    conn = sqlite3.connect("quiz.sqlite")
    cursor = conn.cursor()
    cursor.execute('''SELECT quiz_content.id, question.question, question.answer, question.wrong1, question.wrong2, question.wrong3
                      FROM quiz_content, question
                      WHERE quiz_content.question_id == question.id
                      AND quiz_content.quiz_id == (?)
                      ORDER BY quiz_content.id''', [qid])
    return cursor.fetchall()

def index():
    session['ra'] = 0 #счетчик правильных ответов
    """ Функция возвращает текст документа """
    if request.method == 'GET':
        return '''<form method="POST" action="/">
        <select name="list">
            <option value="1">Времена года</option>
            <option value="2">Игры</option>
        </select>
        <input type="submit" value="Отправить">
        </form>'''
    elif request.method == 'POST':
        session['id'] = request.form.get('list')
        session['question_id'] = -1
        session['questions'] = get_question_after(session['id'])
        return redirect(url_for('test'))
    

def test():
    session['question_id'] += 1
    if request.method == 'POST':
        if session['answer'] == request.form.get('flashki'):
            session['ra'] += 1
    print(session['ra'])
    if session['question_id'] < len(session['questions']):
        spisok = list(session['questions'][session['question_id']][2:])
        random.shuffle(spisok)
        q = session['questions'][session['question_id']]
        session['answer']  = q[2]
        return render_template('html.html', answers=spisok, question=session['questions'][session['question_id']][1])
    else:
        return redirect(url_for('result'))
        

def result():
    return f'''<h2>Правильных ответов: {session['ra']}</h2>
    <form method="GET" action="/">
    <p><input type="submit" value="Вернуться к тестам"></p>
    </form>
    '''

folder = os.getcwd()

# Создаём объект веб-приложения:
app = Flask(__name__, template_folder=folder, static_folder=folder)   # параметр - имя модуля для веб-приложения
                        # значение __name__ содержит корректное имя модуля для текущего файла 
                        # в нём будет значение "__main__", если модуль запускается непосредственно
                        # и другое имя, если модуль подключается

app.add_url_rule('/', 'index', index, methods=['POST', 'GET'])   # создаёт правило для URL:                                        # при получении GET-запроса на адрес '/' на этом сайте
app.add_url_rule('/test', 'test', test, methods=['POST', 'GET'])                                        # будет запускаться функция index (указана третьим параметром)
app.add_url_rule('/result', 'result', result, methods=['POST', 'GET'])                                        # и её значение будет ответом на запрос.
app.config['SECRET_KEY'] = 'VeryStrongKey'                                      # Второй параметр - endpoint, "конечная точка", -
                                       # это строка, которая содержит имя данного правила. 
                                        # Обычно endpoint рекомендуют делать идентичным имени функции, 
                                        # но в сложных приложениях может быть несколько функций с одним именем в разных модулях, 
                                        # и для различения их в пределах всего сайта можно указывать разные endpoint.

if __name__ == "__main__":
    # Запускаем веб-сервер:
    app.run(host=('0,0,0,0')) 