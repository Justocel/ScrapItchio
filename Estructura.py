#Se detalla la estructura de datos a utilizar para almacenar los datos
#Se quiere scrapear la pagina de roguelike de Itch.io
#Se utilizara un diccionario para almacenar los datos de cada juego, con las siguientes claves:
claveshtml = ['game_genre','title game_link','game_text','game_author']
#Luego el nombre para la base de datos
nombrebd = 'roguelike.db'
#Nombre de las columnas
columnasbd = ['genero','titulo','descripcion','autor']

#info para conexion a postgresql
DATABASE_URL='postgresql+psycopg://postgres:Flow34.x@localhost:5432/roguelike'
REQUEST_TIMEOUT_SECONDS=20
RETRY_ATTEMPTS=3
LOG_LEVEL='INFO'

#el proyecto utilizara requests para pedir el html
#luego se utilizara BeautifulSoup para parsear el html y extraer los datos
#luego se utilizara SQLAlchemy para almacenar los datos en la base de datos