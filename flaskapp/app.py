import os

from flask import Flask, render_template, json, request, redirect, session
from flaskext.mysql import MySQL

app = Flask(__name__)

mysql = MySQL()

# MySQL configurations
app.config['MYSQL_DATABASE_USER'] = os.getenv('MYSQL_DATABASE_USER')
app.config['MYSQL_DATABASE_PASSWORD'] = os.getenv('MYSQL_DATABASE_PASSWORD')
app.config['MYSQL_DATABASE_DB'] = os.getenv('MYSQL_DATABASE_DB')
app.config['MYSQL_DATABASE_HOST'] = os.getenv('MYSQL_DATABASE_HOST')

mysql.init_app(app)

# Session signing key. Set FLASK_SECRET_KEY in the deployment. The fallback is
# the old built-in key, which is public on GitHub; it stays only so every
# replica shares one key until the variable is set.
app.secret_key = os.getenv('FLASK_SECRET_KEY')
if not app.secret_key:
    app.logger.warning("FLASK_SECRET_KEY is not set; using the built-in key")
    app.secret_key = 'why would I tell you my secret key?'


def close_quietly(cursor, conn):
    """Close a cursor and connection that may not have been opened."""
    if cursor is not None:
        cursor.close()
    if conn is not None:
        conn.close()


# "/" is the ALB health-check path and where logout redirects.
@app.route("/")
@app.route("/flask")
def main():
    return render_template('index.html')


@app.route('/showSignUp')
def showSignUp():
    return render_template('signup.html')


@app.route('/signUp', methods=['POST'])
def signUp():
    # read the posted values from the UI
    _name = request.form.get('inputName')
    _email = request.form.get('inputEmail')
    _password = request.form.get('inputPassword')

    # validate the received values
    if not (_name and _email and _password):
        return json.dumps({'html': '<span>Enter the required fields</span>'})

    conn = cursor = None
    try:
        conn = mysql.connect()
        cursor = conn.cursor()
        cursor.callproc('sp_createUser', (_name, _email, _password))
        data = cursor.fetchall()

        if len(data) == 0:
            conn.commit()
            return json.dumps({'message': 'User created successfully !'})
        return json.dumps({'error': str(data[0])})
    except Exception as e:
        return json.dumps({'error': str(e)})
    finally:
        close_quietly(cursor, conn)


@app.route('/showSignIn')
def showSignin():
    return render_template('signin.html')


@app.route('/validateLogin', methods=['POST'])
def validateLogin():
    conn = cursor = None
    try:
        _username = request.form['inputEmail']
        _password = request.form['inputPassword']

        conn = mysql.connect()
        cursor = conn.cursor()
        cursor.callproc('sp_validateLogin', (_username,))
        data = cursor.fetchall()
        if len(data) > 0 and data[0][3] == _password:
            session['user'] = data[0][0]
            return redirect('/userHome')
        return render_template('error.html', error='Wrong Email address or Password')
    except Exception as e:
        return render_template('error.html', error=str(e))
    finally:
        close_quietly(cursor, conn)


@app.route('/userHome')
def userHome():
    if session.get('user'):
        return render_template('userHome.html')
    return render_template('error.html', error='Unauthorized Access')


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')


@app.route('/showAddWish')
def showAddWish():
    return render_template('addWish.html')


@app.route('/addWish', methods=['POST'])
def addWish():
    if not session.get('user'):
        return render_template('error.html', error='Unauthorized Access')

    conn = cursor = None
    try:
        _title = request.form['inputTitle']
        _description = request.form['inputDescription']
        _user = session.get('user')

        conn = mysql.connect()
        cursor = conn.cursor()
        cursor.callproc('sp_addWish', (_title, _description, _user))
        data = cursor.fetchall()

        if len(data) == 0:
            conn.commit()
            return redirect('/userHome')
        return render_template('error.html', error='An error occurred!')
    except Exception as e:
        return render_template('error.html', error=str(e))
    finally:
        close_quietly(cursor, conn)


@app.route('/getWish')
def getWish():
    if not session.get('user'):
        return render_template('error.html', error='Unauthorized Access')

    conn = cursor = None
    try:
        _user = session.get('user')

        conn = mysql.connect()
        cursor = conn.cursor()
        cursor.callproc('sp_GetWishByUser', (_user,))
        wishes = cursor.fetchall()

        wishes_dict = [
            {'Id': wish[0], 'Title': wish[1], 'Description': wish[2], 'Date': wish[4]}
            for wish in wishes
        ]
        return json.dumps(wishes_dict)
    except Exception as e:
        return render_template('error.html', error=str(e))
    finally:
        close_quietly(cursor, conn)


if __name__ == "__main__":
    # Debug mode only when asked for, never by default
    app.run(host="0.0.0.0", port=5002, debug=os.getenv('FLASK_DEBUG') == '1')
