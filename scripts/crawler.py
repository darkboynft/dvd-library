import os
import re
import json
import urllib.request
import urllib.parse
import unicodedata
import time
import sys

# Reconfigurar la salida estándar para usar UTF-8 y evitar errores de codificación en consola
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# --- CONFIGURACIÓN ---
TMDB_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI3NzM4ZTk2M2RjYjE0MWM2NzlkODg5MWMxMDU4MjYwMSIsIm5iZiI6MTc3MDI5NzI2Ni4yNjksInN1YiI6IjY5ODQ5N2IyY2YwYjhjOGRlOTRmNjk2MSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.yOQ26n1zGrYCePctNUjg970ApmMgHtb2AL6WLsoNpjU"
WORKSPACE_DIR = r"c:\Users\G713\Downloads\VHS\vhs-library-main"
POSTERS_DIR = os.path.join(WORKSPACE_DIR, "posters")
MOVIES_JS_PATH = os.path.join(WORKSPACE_DIR, "assets", "movies.js")

RAW_TREE = """
+---Acci¾n
ª   ª   19 17.avi
ª   ª   Abierto hasta el Amanecer.avi
ª   ª   Acero Puro.avi
ª   ª   Alien vs Predator.avi
ª   ª   Armageddon.avi
ª   ª   Battle Royale.avi
ª   ª   Bullet Train.avi
ª   ª   Constantine.avi
ª   ª   Daredevil.avi
ª   ª   Deadpool Y Lobezno.mp4
ª   ª   Death Race.avi
ª   ª   Deja Vu.avi
ª   ª   Django.avi
ª   ª   Doctor Extrage.avi
ª   ª   El beso del Drag¾n.avi
ª   ª   El Escuadron Suicida.avi
ª   ª   El Especialista (The Fall Guy).mp4
ª   ª   El Ultimo Gran Heroe.avi
ª   ª   Free Guy.avi
ª   ª   Guerra mundial Z.avi
ª   ª   Guns Akimbo.avi
ª   ª   Hardcore Henry.avi
ª   ª   Infierno azul.avi
ª   ª   Invasi¾n a la tierra.avi
ª   ª   K19.avi
ª   ª   King Kong.avi
ª   ª   Kung Fury.avi
ª   ª   La liga de los hombres extraordinarios.avi
ª   ª   Malditos Bastardos.avi
ª   ª   Origenes Secretos.avi
ª   ª   Pasajero oculto.avi
ª   ª   Peque±os Guerreros.avi
ª   ª   Pokemon Detective Pikachu.avi
ª   ª   Power Rangers.avi
ª   ª   Pulp Fiction.avi
ª   ª   Shaft.avi
ª   ª   Shazam.avi
ª   ª   Sin City.avi
ª   ª   Sin frenos.avi
ª   ª   Sucker Punch.avi
ª   ª   The italian job.avi
ª   ª   Tibur¾n.avi
ª   ª   Todo a la vez en todas partes.avi
ª   ª   Toro.avi
ª   ª   V de Vendetta.avi
ª   ª   Watchmen.avi
ª   ª   Wild Wild West.avi
ª   ª   
ª   +---A todo gas
ª   ª       A todo gas 1.avi
ª   ª       A todo gas 2.avi
ª   ª       
ª   +---Batman
ª   ª       1 Batman.avi
ª   ª       2 Batman vuelve.avi
ª   ª       3 Batman forever.avi
ª   ª       4 Batman y Robin.avi
ª   ª       5 Batman Begins.avi
ª   ª       6 El caballero oscuro.avi
ª   ª       7 El caballero oscuro, La leyenda renace.avi
ª   ª       
ª   +---Deadpool
ª   ª       Deadpool 1.avi
ª   ª       Deadpool 2.avi
ª   ª       
ª   +---HellBoy
ª   ª       Hell Boy 1.avi
ª   ª       Hellboy 2.avi
ª   ª       
ª   +---James Bond
ª   ª       01 007 contra el Dr No.avi
ª   ª       02 Desde Rusia Con Amor.avi
ª   ª       03 Goldfinger.avi
ª   ª       04 Operacion Trueno.avi
ª   ª       05 Solo se vive dos veces.avi
ª   ª       06 007 Al Servicio Secreto De Su Majestad.avi
ª   ª       07 Diamantes Para La Eternidad.avi
ª   ª       08 Vive Y Deja Morir.avi
ª   ª       09 El Hombre De La Pistola De Oro.avi
ª   ª       10 La Espia Que Me Amo.avi
ª   ª       11 Moonraker.avi
ª   ª       12 S¾lo para sus ojos.avi
ª   ª       13 Octopussy.avi
ª   ª       14 Panorama para matar.avi
ª   ª       15 Alta tensi¾n.avi
ª   ª       16 Licencia Para Matar.avi
ª   ª       16 Nunca digas nunca jamßs.avi
ª   ª       17 Goldeneye.avi
ª   ª       18 El ma±ana nunca muere.avi
ª   ª       19 El mundo nunca es suficiente.AVI
ª   ª       20 Muere otro dÝa.avi
ª   ª       21 Casino Royale.avi
ª   ª       22 Quantum of solace.avi
ª   ª       23 Skyfall.avi
ª   ª       24 Spectre.avi
ª   ª       25 Sin Tiempo Para Morir.avi
ª   ª       
ª   +---John Wick
ª   ª       4 Ballerina.mp4
ª   ª       John Wick 1 Otro dia para matar.avi
ª   ª       John Wick 2 Pacto De Sangre.avi
ª   ª       John Wick 3 Parabellum.avi
ª   ª       
ª   +---Kill Bill
ª   ª       Kill Bill vol1.avi
ª   ª       Kill Bill vol2.avi
ª   ª       
ª   +---La jungla de cristal
ª   ª       La jungla de cristal 1.avi
ª   ª       La jungla de cristal 2.avi
ª   ª       La jungla de cristal 3.avi
ª   ª       La jungla de cristal 4.0.avi
ª   ª       
ª   +---La Purga
ª   ª       1 La Purga.avi
ª   ª       2 La Purga, la noche de las bestias.avi
ª   ª       3 Election.avi
ª   ª       4 La Primera Purga La Noche De Las Bestias.avi
ª   ª       
ª   +---Las cronicas de Ridicck
ª   ª       1 Pitch Black.avi
ª   ª       2 Las cronicas de Ridicck.avi
ª   ª       
ª   +---Las Tortugas Ninja
ª   ª       Las Tortugas Ninja 1.avi
ª   ª       Las Tortugas Ninja 2 (El secreto de los mocos verdes).avi
ª   ª       Las Tortugas Ninja 3 (Tortugas en El Tiempo).avi
ª   ª       
ª   +---Ocean's
ª   ª       O11.avi
ª   ª       O12.avi
ª   ª       O13.avi
ª   ª       
ª   +---Red
ª   ª       Red 1.avi
ª   ª       Red 2.avi
ª   ª       
ª   +---Resident Evil
ª   ª       1 Resident Evil.avi
ª   ª       2 Resident Evil Apocalipsis.avi
ª   ª       3 Resident Evil Exticion.avi
ª   ª       
ª   +---Spider-Man
ª   ª       Spider Man 4 Lejos De Casa.avi
ª   ª       Spider Man 5 No Way Home.avi
ª   ª       The Amazing Spider-Man 1.avi
ª   ª       The Amazing Spider-Man 2.avi
ª   ª       
ª   +---Terminator
ª   ª       Terminator 1.avi
ª   ª       Terminator 2 - El juicio final.avi
ª   ª       
ª   +---Venganza
ª   ª       Venganza 1.avi
ª   ª       Venganza 2 Conexi¾n Estambul Venganza.avi
ª   ª       
ª   +---Zombieland
ª           Bienvenidos a Zombieland.avi
ª           Zombieland Mata y Remata.avi
ª           
+---Aventura
ª   ª   Avatar.avi
ª   ª   Conan el Barbaro.avi
ª   ª   Dungeons and Dragons Honor entre ladrones.avi
ª   ª   El Laberinto Del Fauno.avi
ª   ª   Hook (El capitßn Garfio).avi
ª   ª   Jumanji.avi
ª   ª   Las aventuras de Tintin El secreto del Unicornio.avi
ª   ª   Los Goonies.avi
ª   ª   Los Juegos Del Hambre.avi
ª   ª   Nßufrago.avi
ª   ª   Piratas del Caribe.avi
ª   ª   Ready Player One.avi
ª   ª   Seis dÝas y siete noches.avi
ª   ª   Stardust.avi
ª   ª   The Rocketeer.avi
ª   ª   Van Helsing.avi
ª   ª   
ª   +---El se±or de los anillos
ª   ª       1 La comunidad del anillo.avi
ª   ª       2 Las dos torres.avi
ª   ª       3 El retorno del rey.avi
ª   ª       El Hobbit.avi
ª   ª       
ª   +---Indiana Jones
ª   ª       Indiana Jones en busca del Arca Perdida.avi
ª   ª       Indiana Jones y el Tempo Maldito.avi
ª   ª       Indiana Jones y la ·ltima cruzada.avi
ª   ª       
ª   +---La Momia
ª   ª       1 La momia.avi
ª   ª       2 El retorno de la momia.avi
ª   ª       El Rey Escorpi¾n.avi
ª   ª       
ª   +---TECV y LJDN
ª           1 Tras el coraz¾n verde.avi
ª           2 La joya del Nilo.avi
ª           
+---Ciencia Ficci¾n
ª   ª   12 monos.avi
ª   ª   2001 Odisea en el espacio.avi
ª   ª   Arack Attack.avi
ª   ª   Deep Impact.avi
ª   ª   Desafio Total.avi
ª   ª   Distrito 9.avi
ª   ª   DUNE 1.avi
ª   ª   DUNE 2.mp4
ª   ª   El Hombre sin Sombra.avi
ª   ª   El quinto elemento.avi
ª   ª   ET.avi
ª   ª   Frankenstein (1994).avi
ª   ª   Godzilla.avi
ª   ª   Hijo de los hombres.avi
ª   ª   I Am Mother.avi
ª   ª   In Time.avi
ª   ª   Independence day.avi
ª   ª   Interstellar.avi
ª   ª   La Isla.avi
ª   ª   La Llegada.avi
ª   ª   La mosca.avi
ª   ª   La naranja mecanica.avi
ª   ª   Looper.avi
ª   ª   Los sustitutos.avi
ª   ª   Mars Attacks.avi
ª   ª   MatriX.avi
ª   ª   Mickey 17.mkv
ª   ª   Moon.avi
ª   ª   No mires arriba (Dont Look Up).avi
ª   ª   Passengers.avi
ª   ª   Stargate.avi
ª   ª   The Creator.mp4
ª   ª   Yo, robot.avi
ª   ª   
ª   +---Alien
ª   ª       1 Alien El Octavo Pasajero.avi
ª   ª       2 Alien El Regreso.avi
ª   ª       Prometheus.avi
ª   ª       
ª   +---EL planeta de los simios
ª   ª       1 El origen del planeta de los Simios.avi
ª   ª       1 El origen del planeta de los Simios.srt
ª   ª       2 El amanecer del planeta de los simios.avi
ª   ª       3 La guerra del planeta de los simios.avi
ª   ª       4 El planeta de los simios.avi
ª   ª       
ª   +---Gremlins
ª   ª       Gremlins 1.avi
ª   ª       Gremlins 2.avi
ª   ª       
ª   +---Men in Black
ª   ª       Men in black 1.avi
ª   ª       Men In Black 2.avi
ª   ª       Men In Black 3.avi
ª   ª       
ª   +---Parque Jurßsico
ª   ª       Parque jurasico 1.avi
ª   ª       Parque jurasico 2.avi
ª   ª       Parque jurasico 3.avi
ª   ª       
ª   +---Regreso al futuro
ª   ª       Regreso al Futuro 1.avi
ª   ª       Regreso al Futuro 2.avi
ª   ª       Regreso al Futuro 3.avi
ª   ª       
ª   +---STAR WARS
ª           1 La amenaza fantasma.avi
ª           2 El ataque de los clones.avi
ª           3 La Venganza de los Sith.avi
ª           3 Rogue One Una historia de Star Wars.avi
ª           4 La guerra de las galaxias.avi
ª           5 El imperio contraataca.avi
ª           6 El retorno del Jedi.avi
ª           7 El despertar de la Fuerza.avi
ª           8 Los ultimos Jedi.avi
ª           
+---Comedia
ª   ª   3 Bodas de mßs.avi
ª   ª   40 dias y 40 noches.avi
ª   ª   Airbag.avi
ª   ª   Al diablo con el diablo.avi
ª   ª   Amigos.avi
ª   ª   Bean.avi
ª   ª   Beetlejueice.avi
ª   ª   Big.AVI
ª   ª   Campeones.avi
ª   ª   Casi leyendas.avi
ª   ª   Cero en conducta.avi
ª   ª   Como acabar con tu jefe.avi
ª   ª   Como Dios.avi
ª   ª   Con faldas y a lo loco.avi
ª   ª   Criaturas feroces.avi
ª   ª   Di que si.avi
ª   ª   Dick y Jane, Ladrones de risa.avi
ª   ª   Dios mio pero que te hemos hecho.avi
ª   ª   Dos tontos muy tontos.avi
ª   ª   DUPLEX.avi
ª   ª   El a±o de la Garrapata.avi
ª   ª   El Gran Vazquez.avi
ª   ª   El hombre mosca.avi
ª   ª   EL jovencito Frankenstein.avi
ª   ª   El milagro de P. Tinto.avi
ª   ª   El mundo estß loco, loco, loco.avi
ª   ª   George de la Jungla.avi
ª   ª   Jojo Rabbit.avi
ª   ª   Kiki, el amor se hace.avi
ª   ª   La Cortina de Humo.avi
ª   ª   La fiesta de las salchichas.avi
ª   ª   La mßscara.avi
ª   ª   La proposici¾n.avi
ª   ª   La vida de Brian.avi
ª   ª   Little Nicky.avi
ª   ª   Lo que hacemos en las Sombras.avi
ª   ª   Los caballeros de la mesa cuadrada y sus locos seguidores.avi
ª   ª   Los cazafantasmas.avi
ª   ª   Los dioses deben estar locos.avi
ª   ª   Los Picapiedra.avi
ª   ª   Los Pinguinos Del Sr. Poper.avi
ª   ª   Manolito Gafotas.avi
ª   ª   Mentiroso compulsivo.avi
ª   ª   Mi gran noche.avi
ª   ª   Mrs Doubtfire.avi
ª   ª   Padre No Hay Mas Que Uno.avi
ª   ª   Perfectos Desconocidos.avi
ª   ª   Poli De GuarderÝa.avi
ª   ª   Quien Esta Matando a Los Monecos.avi
ª   ª   Radio Encubierta.avi
ª   ª   Ratas A La Carrera.avi
ª   ª   Rebobine, por favor.avi
ª   ª   Resacon en Las Vegas.avi
ª   ª   Rey Gitano.avi
ª   ª   Scott Pilgrim Contra El Mundo.avi
ª   ª   Super Empollonas.avi
ª   ª   Super quien.avi
ª   ª   Superlopez.avi
ª   ª   Tu madre se ha comido a mi perro.avi
ª   ª   Un padre en apuros.avi
ª   ª   Un par de seductores.avi
ª   ª   Un ratoncito duro de roer.avi
ª   ª   Una Pandilla de Pillos.avi
ª   ª   Una Serie de Catastroficas Desdichas.avi
ª   ª   Una terapia peligrosa.avi
ª   ª   Vivir rodando.avi
ª   ª   Zombie Party.avi
ª   ª   ┐Colega donde mi coche.avi
ª   ª   
ª   +---Ace Ventura
ª   ª       Ace Ventura 1 Detective De Mascotas.avi
ª   ª       Ace Ventura 2 Operacion Africa.avi
ª   ª       
ª   +---Agarralo como puedas
ª   ª       Agarralo Como Puedas 1.avi
ª   ª       Agarralo Como Puedas 2 y Medio.avi
ª   ª       Agarralo Como Puedas 3 y un tercio El insulto final.avi
ª   ª       
ª   +---Asterix y Obelix
ª   ª       AstÚrix y ObÚlix 1 - Contra CÚsar.avi
ª   ª       AstÚrix y ObÚlix 2 - Misi¾n Cleopatra.avi
ª   ª       
ª   +---Aterriza como puedas
ª   ª       Aterriza como puedas 1.avi
ª   ª       Aterriza como puedas 2.avi
ª   ª       
ª   +---El mundo es
ª   ª       El mundo es nuestro.avi
ª   ª       El Mundo Es Suyo.avi
ª   ª       
ª   +---Este chico es un demonio
ª   ª       Este chico es un demonio 1.avi
ª   ª       Este chico es un demonio 2.avi
ª   ª       
ª   +---Hora Punta
ª   ª       Hora Punta 1.avi
ª   ª       Hora Punta 2.avi
ª   ª       Hora Punta 3.avi
ª   ª       
ª   +---Hot Shot
ª   ª       Hot Shot.avi
ª   ª       Hot Shots 2.avi
ª   ª       
ª   +---Johnny English
ª   ª       1 Johnny English.avi
ª   ª       2 Johnny English Returns.avi
ª   ª       
ª   +---La familia Adams
ª   ª       La Familia Addams 1.avi
ª   ª       La Familia Addams 2.avi
ª   ª       
ª   +---Loca academia de policÝa
ª   ª       Loca academia de policia 1.avi
ª   ª       Loca academia de policia 2.avi
ª   ª       Loca academia de policia 3.avi
ª   ª       Loca academia de policia 4.avi
ª   ª       Loca Academia De Policia 5.avi
ª   ª       Loca academia de policia 6.avi
ª   ª       Loca Academia De Policia 7.mpg
ª   ª       
ª   +---Los padres de el-la
ª   ª       1 Los padres de ella.avi
ª   ª       2 Los padres de Úl.avi
ª   ª       3 Ellos son los padres.avi
ª   ª       
ª   +---Solo en casa
ª           Solo en casa 1.avi
ª           Solo en casa 2, Perdido en Nueva York.avi
ª           Solo En Casa 3.avi
ª           
+---Dibujos
ª   ª   Anastasia.avi
ª   ª   Arrugas.avi
ª   ª   Balto, la leyenda del perro esquimal.avi
ª   ª   Bobs Burgers La Pelicula.avi
ª   ª   Canta.avi
ª   ª   Capitan Calzoncillos.avi
ª   ª   Capitßn Harlock.avi
ª   ª   Carlitos y Snoopy.avi
ª   ª   Chicken run, evasion en la granja.avi
ª   ª   Ciguenias.avi
ª   ª   Como entrenar a tu Drag¾n.avi
ª   ª   Donde esta Anne Frank.avi
ª   ª   El gigante de hierro.avi
ª   ª   El guardian de las palabras.avi
ª   ª   El Malvado Zorro Feroz.avi
ª   ª   El Principe de Egipto.avi
ª   ª   En busca del valle encantado.avi
ª   ª   Flow.mp4
ª   ª   Heavy Metal.avi
ª   ª   HormigaZ [ AntZ].avi
ª   ª   Hotel Transilvania.avi
ª   ª   Klaus.mp4
ª   ª   Kubo y las dos cuerdas mßgicas.avi
ª   ª   La Espada Magica.avi
ª   ª   La novia cadaver.avi
ª   ª   La oveja Shaun.avi
ª   ª   La ruta hacÝa El Dorado.avi
ª   ª   La tortuga roja.avi
ª   ª   La Vida De Calabacin.avi
ª   ª   Las guerreras K-pop.mp4
ª   ª   Lorax En Busca De La Trufula Perdida.avi
ª   ª   Los Mitchell Contra Las Maquinas.avi
ª   ª   Los Mundos De Coraline.avi
ª   ª   Los Rugrats.avi
ª   ª   Los Simpson.avi
ª   ª   Los Telenecos En La Isla Del Tesoro.avi
ª   ª   Los tipos malos.avi
ª   ª   Megamind.avi
ª   ª   Mortadelo y Filem¾n contra Jimmy el Cachondo.avi
ª   ª   Numero 9.avi
ª   ª   Persepolis.avi
ª   ª   Piratas.avi
ª   ª   Planet 51.avi
ª   ª   Pulgarcita.avi
ª   ª   Rango.avi
ª   ª   Ratonpolis.avi
ª   ª   Robot Salvaje.mp4
ª   ª   Space Jam Nuevas leyendas.avi
ª   ª   Space Jam.avi
ª   ª   Spirit El Corcel Indomable.avi
ª   ª   Tadeo Jones.avi
ª   ª   Teen Titans Go La Pelicula.avi
ª   ª   The Super Mario Bros Movie.avi
ª   ª   TITAN S.A..avi
ª   ª   Wolfwalkers.avi
ª   ª   Your Name.avi
ª   ª   ┐Quien enga±¾ a Roger Rabbit.avi
ª   ª   
ª   +---Anime
ª   ª       Animatrix.avi
ª   ª       Capitßn Harlock La Arcadia de mi juventud.avi
ª   ª       Cowboy Bebop La PelÝcula.avi
ª   ª       Interstella 5555.avi
ª   ª       
ª   +---Asterix y Obelix
ª   ª       1 AstÚrix El Galo.avi
ª   ª       2 AstÚrix y Cleopatra.avi
ª   ª       3 AstÚrix Y Obelix - Las 12 Pruebas.avi
ª   ª       4 AstÚrix y la sorpresa del CÚsar.avi
ª   ª       5 AstÚrix En Breta±a.avi
ª   ª       6 AstÚrix El Golpe de Menhir.avi
ª   ª       7 AstÚrix En AmÚrica.avi
ª   ª       8 AstÚrix Y Los Vikingos.avi
ª   ª       Asterix El Secreto De La Pocion Magica.avi
ª   ª       Asterix La residencia de los dioses.avi
ª   ª       
ª   +---Batman
ª   ª       1 Batman - under the Red Hood.avi
ª   ª       2 El hijo de Batman.avi
ª   ª       3 Batman vs. Robin.avi
ª   ª       4 Batman Mala Sangre.avi
ª   ª       Batman - La mascara del fantasma.avi
ª   ª       Batman del futuro - El retorno del Joker.avi
ª   ª       Batman Gotham a luz de gas.avi
ª   ª       Batman Guardian de Gotham.avi
ª   ª       Batman Ninja.avi
ª   ª       Batman Unlimited 01 - Instinto animal.avi
ª   ª       Batman Unlimited 02 - Maquinas vs. Monstruos.avi
ª   ª       Batman vs Las Tortugas Ninja.avi
ª   ª       Batman, A±o Uno.avi
ª   ª       Batman, el regreso del Caballero Oscuro Part1.avi
ª   ª       Batman, el regreso del Caballero Oscuro Part2.avi
ª   ª       Deathstroke Caballeros y Dragones.avi
ª   ª       Escuadr¾n Suicida - Consecuencias infernales.avi
ª   ª       Superman Hijo Rojo.avi
ª   ª       Un pequeno Batman Navide±o.mp4
ª   ª       
ª   +---Disney
ª   ª       101 Dalmatas.avi
ª   ª       Aladdin 1.avi
ª   ª       Aladdin 2 - El Retorno de Jafar.avi
ª   ª       AladdÝn 3 y el Rey de los ladrones.avi
ª   ª       Alicia en el PaÝs de las Maravillas.avi
ª   ª       Atlantis, El imperio perdido.avi
ª   ª       Blancanieves y los siete enanitos.avi
ª   ª       El Emperador y sus Locuras.avi
ª   ª       El jorobado de Notre Dame.avi
ª   ª       El Libro De La Selva.avi
ª   ª       El planeta del tesoro.avi
ª   ª       El rey le¾n.avi
ª   ª       El Zapatero y la Princesa.avi
ª   ª       Encanto.avi
ª   ª       Fantasia 1940.avi
ª   ª       Fantasia 2000.avi
ª   ª       Hercules.avi
ª   ª       Hermano oso.avi
ª   ª       La Bella y la Bestia.avi
ª   ª       La Cenicienta.avi
ª   ª       La sirenita.avi
ª   ª       Lilo & Stitch.avi
ª   ª       MerlÝn El Encantador.avi
ª   ª       Mulan.avi
ª   ª       Pesadilla antes de navidad.avi
ª   ª       Peter Pan.avi
ª   ª       Phineas and Ferb Star Wars.avi
ª   ª       Phineas y Ferb Candace contra el Universo.avi
ª   ª       Phineas y Ferb La pelicula A traves de la segunda dimension.avi
ª   ª       Phineas y Ferb Misi¾n Marvel.avi
ª   ª       Pinocho.avi
ª   ª       Pocahontas.avi
ª   ª       Ralph Rompe Internet.avi
ª   ª       Rompe Ralph.avi
ª   ª       Tarzßn.avi
ª   ª       Tiana y el Sapo.avi
ª   ª       Vaiana.avi
ª   ª       Zootr¾polis.avi
ª   ª       
ª   +---Gru, mi villano favorito
ª   ª       1 Gru, mi villano favorito.avi
ª   ª       2 Gru 2, mi villano favorito.avi
ª   ª       Gru 3 Mi Villano Favorito.avi
ª   ª       
ª   +---Hayao Miyazaki
ª   ª       El Castillo Ambulante.avi
ª   ª       El viaje de Chihiro.avi
ª   ª       La princesa Mononoke.avi
ª   ª       Mi Vecino Totoro.avi
ª   ª       Nicky, aprendiz de bruja.avi
ª   ª       Ponyo.avi
ª   ª       Tales From Earthsea.avi
ª   ª       
ª   +---ICE AGE
ª   ª       Ice Age 1.avi
ª   ª       Ice Age 2 - El deshielo.avi
ª   ª       Ice Age 3 - El Origen De Los Dinosaurios.avi
ª   ª       Ice Age 4 - La formaci¾n de los continentes.avi
ª   ª       Ice Age 5 - El Gran  Cataclismo.avi
ª   ª       Scrat-tiempo de bellotasbien.avi
ª   ª       
ª   +---La Princesa Cisne
ª   ª       1 La Princesa Cisne.avi
ª   ª       2 La Princesa Cisne - El Secreto del Castillo.avi
ª   ª       
ª   +---Lego
ª   ª       Batman La LEGO.avi
ª   ª       La LEGO Pelicula 2.avi
ª   ª       La LEGO pelÝcula 1.avi
ª   ª       
ª   +---PIXAR
ª   ª       Bichos.avi
ª   ª       Big Hero 6.avi
ª   ª       Brave.avi
ª   ª       Buscando a Dory.avi
ª   ª       Buscando a Nemo.avi
ª   ª       Cars 1.avi
ª   ª       Cars 2.avi
ª   ª       Cars 3.avi
ª   ª       Coco.avi
ª   ª       Del revÚs (Inside Out).avi
ª   ª       Del revÚs 2.avi
ª   ª       Enredados.avi
ª   ª       Frozen.avi
ª   ª       Los Increibles 1.avi
ª   ª       Los Increibles 2.avi
ª   ª       Luca.avi
ª   ª       Mounstruos S.A..avi
ª   ª       Mounstruos University.avi
ª   ª       Onward.avi
ª   ª       Ratatouille.avi
ª   ª       Red.avi
ª   ª       Soul.avi
ª   ª       Toy story 1.avi
ª   ª       Toy Story 2.avi
ª   ª       Toy Story 3.avi
ª   ª       Toy Story 4.avi
ª   ª       UP.AVI
ª   ª       Wall-e.avi
ª   ª       
ª   +---Shrek
ª   ª       El gato con botas El ultimo deseo.avi
ª   ª       El Gato Con Botas.avi
ª   ª       Shrek 1.avi
ª   ª       Shrek 2.avi
ª   ª       Shrek 3.avi
ª   ª       Shrek 4, felices para siempre.avi
ª   ª       
ª   +---SpiderMan Multiverse
ª   ª       1 Spider-Man Un Nuevo Universo.avi
ª   ª       2 Spider-Man Cruzando el Multiverso.mkv
ª   ª       
ª   +---Star Wars Clone Wars
ª           Star Wars - Clone wars. Parte 1.avi
ª           Star Wars - Clone wars. Parte 2.avi
ª           
+---Drama
ª       12 Hombres sin piedad.avi
ª       A Ghost Story.avi
ª       Amadeus.avi
ª       American history X.avi
ª       Atrapame si puedes.avi
ª       Babe el cerdito valiente.avi
ª       Babylon.avi
ª       Bugonia.mp4
ª       Cadena perpetua.avi
ª       Camino.avi
ª       Casper.avi
ª       Crash.avi
ª       Cruzando el limite.avi
ª       El Aceite De La Vida.avi
ª       El Buen Patron.avi
ª       El callejon de las almas perdidas.avi
ª       El Camino Una Pelicula De Breaking Bad.avi
ª       El Golpe.avi
ª       El Guerrero Pacifico.avi
ª       El hombre elefante.avi
ª       El Maquinista.avi
ª       El mÚdico.avi
ª       El ni±o con el pijama de rayas.avi
ª       El perfume.avi
ª       El se±or de la guerra.avi
ª       El show de Truman.avi
ª       El tren de la vida.avi
ª       El ultimo duelo.avi
ª       EL vuelo.avi
ª       En Busca De Bobby Fischer.avi
ª       En busca de la felicidad.avi
ª       En tierra de hombres.avi
ª       Fahrenheit 451.avi
ª       Forest Gump.avi
ª       Funny games.avi
ª       Gracias por fumar.avi
ª       Gran Torino.avi
ª       Hachiko.avi
ª       Horns.avi
ª       Jack.avi
ª       Joker.avi
ª       La Carretera.avi
ª       La escafandra de  la mariposa.avi
ª       La familia BÚlier.avi
ª       La Guerra De Las Corrientes.avi
ª       La invenci¾n de Hugo.avi
ª       La lista de Schindler.avi
ª       La llave mßgica.avi
ª       La Mujer Papa 01.avi
ª       La Mujer Papa 02.avi
ª       La ola.avi
ª       La terminal.avi
ª       La Vida es Bella.avi
ª       Lobo.avi
ª       Los Fantasmas de Goya.avi
ª       Loving Vincent.avi
ª       Matilda.avi
ª       Millium dollar baby.avi
ª       No es paÝs para viejos.avi
ª       Parasitos.avi
ª       Patch Adams.avi
ª       Peque±a Adios.avi
ª       Piratas de Silicon Valley.avi
ª       Rental Family (Familia De Alquiler).mp4
ª       Requiem por un Sue±o.avi
ª       Solo Mia.avi
ª       Sorda.mp4
ª       Trainspotting.avi
ª       Una historia casi divertida.avi
ª       
+---Epicos
ª       300.avi
ª       Centurion.avi
ª       El Reino de los Cielos.avi
ª       Gladiator.avi
ª       
+---Musical
ª       Bohemian Rhapsody.avi
ª       Cantando bajo la lluvia.avi
ª       El gran showman.avi
ª       Grease.avi
ª       Heavy Metal.mp4
ª       Marypoppins.avi
ª       Moulin Rouge.avi
ª       Sweeney Todd.avi
ª       
+---Romßnticas
ª       500 Dias Juntos.avi
ª       Amelie.avi
ª       American Beauty.avi
ª       Amor inmortal.avi
ª       Big Fish.avi
ª       Con derecho a roce.avi
ª       Crazy, Stupid, Love.avi
ª       Drßcula.avi
ª       Eduardo Manostijeras.avi
ª       El diario de Bridget Jones 1.avi
ª       El diario de bridget jones 2 (Sobrevivire).avi
ª       El efecto mariposa.avi
ª       El Gran Gatsby.avi
ª       Ghost.avi
ª       Her.avi
ª       La cruda realidad.avi
ª       La forma del agua.avi
ª       Lio Embarazoso.avi
ª       Love actually.avi
ª       Ocho Apellidos Vascos.avi
ª       Olvidate de mi.avi
ª       PD Te Quiero.avi
ª       Titanic.avi
ª       
+---Suspense
ª   ª   127 horas.avi
ª   ª   Ahora me ves.avi
ª   ª   Bajocero.avi
ª   ª   Celda 211.avi
ª   ª   Cellular.avi
ª   ª   Cerdita.avi
ª   ª   Civil War.mp4
ª   ª   Collateral.avi
ª   ª   Con la muerte en los talones.avi
ª   ª   Conclave.mp4
ª   ª   Contagio.avi
ª   ª   Culpable.avi
ª   ª   Dejame salir.avi
ª   ª   Durante La Tormenta.avi
ª   ª   El Bar.avi
ª   ª   El buen hijo.avi
ª   ª   El cabo del miedo 1962.avi
ª   ª   El cabo del miedo 1991.avi
ª   ª   El Cisne Negro.avi
ª   ª   El coleccionista de huesos.avi
ª   ª   El desconocido.avi
ª   ª   El fugitivo.avi
ª   ª   El Hoyo.avi
ª   ª   El Metodo.avi
ª   ª   El orfanato.AVI
ª   ª   El truco final.avi
ª   ª   Enterrado.avi
ª   ª   Exam.avi
ª   ª   Fin.avi
ª   ª   Freeze Frame.avi
ª   ª   Grand Piano.avi
ª   ª   La Isla Minima.avi
ª   ª   La mano que mece la cuna.avi
ª   ª   La piel que habito.avi
ª   ª   La Sustancia.mp4
ª   ª   La Trampa.mp4
ª   ª   Los pßjaros.avi
ª   ª   Los renglones torcidos de Dios.avi
ª   ª   Memento.avi
ª   ª   Mientras duermes.avi
ª   ª   N║23.avi
ª   ª   Open de Windows.avi
ª   ª   Origen.avi
ª   ª   Perdida.avi
ª   ª   Pieles.avi
ª   ª   Posesion.avi
ª   ª   Premonici¾n.avi
ª   ª   Psicosis.avi
ª   ª   Que Dios nos perdone.avi
ª   ª   Retratos de una obsesi¾n.avi
ª   ª   Searching.avi
ª   ª   Seduciendo a un extra±o.avi
ª   ª   Seven.avi
ª   ª   Shutter Island.avi
ª   ª   Sin identidad.avi
ª   ª   Tarde para la ira.avi
ª   ª   Tenet.avi
ª   ª   Tesis.avi
ª   ª   Tiempo.avi
ª   ª   Toc Toc.avi
ª   ª   Un ciudadano ejemplar.avi
ª   ª   VÚrtigo.avi
ª   ª   ┌ltima llamada.avi
ª   ª   
ª   +---Hannibal
ª   ª       El silencio de los corderos.avi
ª   ª       Hannibal.avi
ª   ª       
ª   +---SAW
ª           Saw 1.avi
ª           Saw 2.avi
ª           Saw 3.avi
ª           Saw 4.avi
ª           Saw 5.avi
ª           Saw 6.avi
ª           Saw 7.avi
ª           Saw 8.avi
ª           
+---Terror
    ª   Barbarian.avi
    ª   Destino final.avi
    ª   El exorcista.avi
    ª   El grito.AVI
    ª   El Hombre Invisible.avi
    ª   El juego del mal.avi
    ª   El resplandor.avi
    ª   El sexto sentido.avi
    ª   El ·ltimo escalon.avi
    ª   Frßgiles.avi
    ª   Gothika.avi
    ª   Habitaci¾n 1408.avi
    ª   Heretic.mp4
    ª   La abuela.avi
    ª   La casa de cera.avi
    ª   La Hermanastra Fea.mp4
    ª   La mujer de Negro.avi
    ª   La profecÝa 666.avi
    ª   Lo que la verdad esconde.avi
    ª   Los Pecadores (Sinners).mp4
    ª   Nosotros.avi
    ª   The Faculty.avi
    ª   The Ring.avi
    ª   Train to Busan.avi
    ª   Un lugar tranquilo 2.avi
    ª   
    +---28
    ª       28 DÝas despuÚs.mp4
    ª       28 Semanas DespuÚs.mp4
    ª       
    +---REC
            REC 1.avi
            REC 2.avi
            REC 3.avi
            REC 4.avi
"""

def slugify(text):
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('utf-8')
    text = text.lower()
    text = re.sub(r'[^a-z0-9]+', '_', text)
    return text.strip('_')

def decode_tree_text(text):
    replacements = {
        '¾': 'ó',
        '±': 'ñ',
        'ß': 'á',
        'Ý': 'í',
        'Ú': 'é',
        '·': 'ú',
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text

def parse_tree(raw_tree_str):
    lines = raw_tree_str.strip().split('\n')
    movies = []
    
    current_category = None
    current_subcategory = None
    
    for line in lines:
        cleaned_line = decode_tree_text(line).strip()
        if not cleaned_line:
            continue
            
        if cleaned_line.startswith("+---"):
            current_category = cleaned_line[4:].strip()
            current_subcategory = None
            continue
            
        sub_dir_match = re.search(r'\+---([^+]+)$', cleaned_line)
        if sub_dir_match and ("+" in cleaned_line):
            current_subcategory = sub_dir_match.group(1).strip()
            continue
            
        file_match = re.search(r'([^\sª+|]+)\.(avi|mp4|mkv|mpg|AVI|MKV|MP4|SRT|srt)$', cleaned_line)
        if file_match:
            filename = cleaned_line.split("   ")[-1].strip()
            ext = filename.rsplit('.', 1)[-1].lower()
            if ext == 'srt':
                continue
                
            raw_title = filename.rsplit('.', 1)[0]
            
            movies.append({
                "raw_filename": filename,
                "raw_title": raw_title,
                "category": current_category,
                "subCategory": current_subcategory if current_subcategory else current_category,
                "folderPath": f"{current_category} > {current_subcategory}" if current_subcategory else current_category
            })
            
    return movies

def clean_movie_title(title):
    if title == "19 17":
        return "1917"
    if title == "300":
        return "300"
    if title.startswith("28 Dias") or title.startswith("28 D"):
        return "28 días después"
    if title.startswith("28 Semanas") or title.startswith("28 S"):
        return "28 semanas después"
        
    match = re.match(r'^(\d+)\s+(.*)$', title)
    if match:
        num = match.group(1)
        rest = match.group(2)
        if num not in ['19', '28', '300']:
            title = rest
            
    title_mappings = {
        "Doctor Extrage": "Doctor Strange",
        "El Especialista (The Fall Guy)": "The Fall Guy",
        "El Ultimo Gran Heroe": "El último gran héroe",
        "Pequeños Guerreros": "Pequeños guerreros",
        "El beso del Dragón": "El beso del dragón",
        "Invasión a la tierra": "Invasión a la tierra",
        "Tiburón": "Tiburón",
        "La liga de los hombres extraordinarios": "La liga de los hombres extraordinarios",
        "Malditos Bastardos": "Malditos bastardos",
        "Pasajero oculto": "Pasajero oculto",
        "Origenes Secretos": "Orígenes secretos",
        "Sin frenos": "Sin frenos",
        "Todo a la vez en todas partes": "Todo a la vez en todas partes",
        "TECV y LJDN": "Tras el corazón verde",
        "1 Tras el corazón verde": "Tras el corazón verde",
        "2 La joya del Nilo": "La joya del Nilo",
        "Las cronicas de Ridicck": "Las crónicas de Riddick",
        "1 Pitch Black": "Pitch Black",
        "2 Las cronicas de Ridicck": "Las crónicas de Riddick",
        "Beetlejueice": "Beetlejuice",
        "EL jovencito Frankenstein": "El jovencito Frankenstein",
        "George de la Jungla": "George de la selva",
        "Como Dios": "Como Dios",
        "Dos tontos muy tontos": "Dos tontos muy tontos",
        "Un ratoncito duro de roer": "Un ratoncito duro de roer",
        "Una Serie de Catastroficas Desdichas": "Una serie de catastróficas desdichas de Lemony Snicket",
        "Zombie Party": "Zombie Party",
        "Colega donde mi coche": "¿Colega, dónde está mi coche?",
        "Astéríx y Obélíx 1 - Contra Cúsar": "Astérix y Obélix contra César",
        "Astéríx y Obélíx 2 - Misión Cleopatra": "Astérix y Obélix: Misión Cleopatra",
        "Johnny English Returns": "Johnny English Reborn",
        "Solo en casa 2, Perdido en Nueva York": "Solo en casa 2: Perdido en Nueva York",
        "Bobs Burgers La Pelicula": "Bob's Burgers: La película",
        "Chicken run, evasion en la granja": "Chicken Run: Evasión en la granja",
        "Donde esta Anne Frank": "Dónde está Anne Frank",
        "El guardian de las palabras": "El guardián de las palabras",
        "La ruta hacía El Dorado": "La ruta hacia El Dorado",
        "La oveja Shaun": "La oveja Shaun: La película",
        "La Vida De Calabacin": "La vida de Calabacín",
        "Las guerreras K-pop": "K-Pop: Demon Hunters",
        "Lorax En Busca De La Trufula Perdida": "Lorax: En busca de la trúfula perdida",
        "Your Name": "Your Name",
        "Quien engañó a Roger Rabbit": "¿Quién engañó a Roger Rabbit?",
        "Capitán Harlock La Arcadia de mi juventud": "Mi juventud en la Arcadia",
        "Interstella 5555": "Interstella 5555",
        "Astéríx El Galo": "Astérix el Galo",
        "Astéríx y Cleopatra": "Astérix y Cleopatra",
        "Astéríx Y Obelix - Las 12 Pruebas": "Las doce pruebas de Astérix",
        "Astéríx y la sorpresa del César": "Astérix y la sorpresa del César",
        "Astéríx En Bretaña": "Astérix en Bretaña",
        "Astéríx El Golpe de Menhir": "Astérix y el golpe de menhir",
        "Astéríx En América": "Astérix en América",
        "Astéríx Y Los Vikingos": "Astérix y los vikingos",
        "Asterix El Secreto De La Pocion Magica": "Astérix: El secreto de la poción mágica",
        "Asterix La residencia de los dioses": "Astérix: La residencia de los dioses",
        "Batman del futuro - El retorno del Joker": "Batman del futuro: El regreso del Joker",
        "Batman Gotham a luz de gas": "Batman: Gotham de luz de gas",
        "Batman Guardian de Gotham": "Batman: Guardián de Gotham",
        "Batman, Año Uno": "Batman: Año uno",
        "Batman, el regreso del Caballero Oscuro Part1": "Batman: El regreso del Caballero Oscuro, parte 1",
        "Batman, el regreso del Caballero Oscuro Part2": "Batman: El regreso del Caballero Oscuro, parte 2",
        "Escuadrón Suicida - Consecuencias infernales": "Escuadrón Suicida: Deuda de sangre",
        "Superman Hijo Rojo": "Superman: Hijo rojo",
        "Un pequeno Batman Navideño": "Navidades con el pequeño Batman",
        "Aladdín 3 y el Rey de los ladrones": "Aladdin y el rey de los ladrones",
        "El Emperador y sus Locuras": "El emperador y sus locuras",
        "El planeta del tesoro": "El planeta del tesoro",
        "El Zapatero y la Princesa": "El zapatero y la princesa",
        "La sirenita": "La sirenita",
        "Lilo & Stitch": "Lilo & Stitch",
        "Merlín El Encantador": "Merlín el encantador",
        "Ralph Rompe Internet": "Ralph rompe Internet",
        "Rompe Ralph": "Rompe Ralph",
        "Tiana y el Sapo": "Tiana y el sapo",
        "Vaiana": "Vaiana",
        "Zootrópolis": "Zootrópolis",
        "Gru, mi villano favorito": "Gru, mi villano favorito",
        "Tales From Earthsea": "Cuentos de Terramar",
        "Scrat-tiempo de bellotasbien": "No Time for Nuts",
        "La Princesa Cisne - El Secreto del Castillo": "La princesa cisne II: El secreto del castillo",
        "Batman La LEGO": "Batman: La LEGO película",
        "La LEGO Pelicula 2": "La LEGO película 2",
        "La LEGO película 1": "La LEGO película",
        "Del revés (Inside Out)": "Del revés",
        "Mounstruos S.A.": "Monstruos, S.A.",
        "Mounstruos University": "Monstruos University",
        "Shrek 4, felices para siempre": "Shrek: Felices para siempre",
        "1 Spider-Man Un Nuevo Universo": "Spider-Man: Un nuevo universo",
        "2 Spider-Man Cruzando el Multiverso": "Spider-Man: Cruzando el multiverso",
        "Star Wars - Clone wars. Parte 1": "Star Wars: Clone Wars",
        "Star Wars - Clone wars. Parte 2": "Star Wars: Clone Wars",
        "12 Hombres sin piedad": "12 hombres sin piedad",
        "Bugonia": "Bugonia",
        "El Aceite De La Vida": "El aceite de la vida",
        "El Buen Patron": "El buen patrón",
        "El callejon de las almas perdidas": "El callejón de las almas perdidas",
        "El Camino Una Pelicula De Breaking Bad": "El Camino: Una película de Breaking Bad",
        "El Guerrero Pacifico": "El guerrero pacífico",
        "El médico": "El médico",
        "El niño con el pijama de rayas": "El niño con el pijama de rayas",
        "El señor de la guerra": "El señor de la guerra",
        "El show de Truman": "El show de Truman",
        "El tren de la vida": "El tren de la vida",
        "El ultimo duelo": "El último duelo",
        "El vuelo": "El vuelo",
        "En Busca De Bobby Fischer": "En busca de Bobby Fischer",
        "En busca de la felicidad": "En busca de la felicidad",
        "En tierra de hombres": "En tierra de hombres",
        "La escafandra de  la mariposa": "La escafandra y la mariposa",
        "La familia Bélier": "La familia Bélier",
        "La Guerra De Las Corrientes": "La guerra de las corrientes",
        "La invención de Hugo": "La invención de Hugo",
        "La Mujer Papa 01": "La Papisa",
        "La Mujer Papa 02": "La Papisa",
        "Los Fantasmas de Goya": "Los fantasmas de Goya",
        "Millium dollar baby": "Million Dollar Baby",
        "No es país para viejos": "No es país para viejos",
        "Pequeña Adios": "Adiós pequeña adiós",
        "Piratas de Silicon Valley": "Piratas de Silicon Valley",
        "Rental Family (Familia De Alquiler)": "Rental Family",
        "Requiem por un Sueño": "Réquiem por un sueño",
        "Solo Mia": "Sólo mía",
        "Una historia casi divertida": "Una historia casi divertida",
        "El Reino de los Cielos": "El reino de los cielos",
        "Bohemian Rhapsody": "Bohemian Rhapsody",
        "El gran showman": "El gran showman",
        "500 Dias Juntos": "500 días juntos",
        "Amelie": "Amélie",
        "Con derecho a roce": "Con derecho a roce",
        "El efecto mariposa": "El efecto mariposa",
        "Ocho Apellidos Vascos": "Ocho apellidos vascos",
        "Olvidate de mi": "¡Olvídate de mí!",
        "PD Te Quiero": "Posdata: Te quiero",
        "Ahora me ves": "Ahora me ves...",
        "Bajocero": "Bajocero",
        "Cerdita": "Cerdita",
        "Conclave": "Cónclave",
        "El cabo del miedo 1962": "El cabo del terror",
        "El cabo del miedo 1991": "El cabo del miedo",
        "El Cisne Negro": "Cisne negro",
        "El truco final": "El truco final (The Prestige)",
        "Freeze Frame": "Freeze Frame",
        "La Isla Minima": "La isla mínima",
        "La piel que habito": "La piel que habito",
        "La Sustancia": "The Substance",
        "La Trampa": "La trampa",
        "Los pájaros": "Los pájaros",
        "Los renglones torcidos de Dios": "Los renglones torcidos de Dios",
        "Premonición": "Premonición",
        "Que Dios nos perdone": "Que Dios nos perdone",
        "Retratos de una obsesión": "Retratos de una obsesión",
        "Seduciendo a un extraño": "Seduciendo a un extraño",
        "Tarde para la ira": "Tarde para la ira",
        "Última llamada": "Última llamada",
        "El silencio de los corderos": "El silencio de los corderos",
        "Destino final": "Destino final",
        "El Hombre Invisible": "El hombre invisible",
        "El juego del mal": "El juego del mal",
        "El sexto sentido": "El sexto sentido",
        "El último escalon": "El último escalón",
        "Frágiles": "Frágiles",
        "Habitación 1408": "1408",
        "La abuela": "La abuela",
        "La casa de cera": "La casa de cera",
        "La Hermanastra Fea": "La hermanastra fea",
        "La mujer de Negro": "La mujer de negro",
        "La profecía 666": "La profecía",
        "Los Pecadores (Sinners)": "Sinners",
        "Nosotros": "Nosotros",
        "Un lugar tranquilo 2": "Un lugar tranquilo 2",
    }
    
    if "Deadpool Y Lobezno" in title:
        return "Deadpool y Lobezno"
    if "Detective Pikachu" in title:
        return "Pokémon Detective Pikachu"
        
    if title in title_mappings:
        return title_mappings[title]
        
    return title

def query_tmdb_search(title, year=None):
    query_params = {
        "query": title,
        "language": "es-ES"
    }
    if year:
        query_params["primary_release_year"] = str(year)
        
    url = "https://api.themoviedb.org/3/search/movie?" + urllib.parse.urlencode(query_params)
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {TMDB_TOKEN}",
        "Accept": "application/json"
    })
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            return data.get('results', [])
    except Exception as e:
        return []

def query_tmdb_details(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?append_to_response=credits&language=es-ES"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {TMDB_TOKEN}",
        "Accept": "application/json"
    })
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode('utf-8'))
    except Exception as e:
        return None

def download_image(url, dest_path):
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        })
        with urllib.request.urlopen(req) as response, open(dest_path, 'wb') as out_file:
            out_file.write(response.read())
        return True
    except Exception as e:
        return False

def main():
    if not os.path.exists(POSTERS_DIR):
        os.makedirs(POSTERS_DIR)
        
    movies_list = parse_tree(RAW_TREE)
    total = len(movies_list)
    print(f"Total peliculas a procesar: {total}")
    
    results_cache = {}
    processed_movies = []
    ambiguous_report = []
    not_found_report = []
    
    # Mapeo directo ID para evitar ambigüedades
    direct_tmdb_ids = {
        "1917": 530915,
        "Abierto hasta el Amanecer": 755,
        "Acero Puro": 39254,
        "Alien vs Predator": 1572,
        "Armageddon": 95,
        "Battle Royale": 10105,
        "Bullet Train": 718930,
        "Constantine": 7214,
        "Daredevil": 9480,
        "Deadpool y Lobezno": 533535,
        "Death Race": 10428,
        "Deja Vu": 7551,
        "Django": 10714,
        "Doctor Strange": 284052,
        "El beso del dragón": 11579,
        "El Escuadron Suicida": 436969,
        "The Fall Guy": 746034,
        "El último gran héroe": 9516,
        "Free Guy": 550988,
        "Guerra mundial Z": 72190,
        "Guns Akimbo": 512200,
        "Hardcore Henry": 307081,
        "Infierno azul": 332567,
        "Invasión a la tierra": 44943,
        "K19": 8665,
        "King Kong": 254,
        "Kung Fury": 339792,
        "La liga de los hombres extraordinarios": 11847,
        "Malditos bastardos": 16869,
        "Orígenes secretos": 625902,
        "Pasajero oculto": 675327,
        "Pequeños guerreros": 11503,
        "Pokémon Detective Pikachu": 447404,
        "Power Rangers": 145135,
        "Pulp Fiction": 680,
        "Shaft": 10878,
        "Shazam": 351286,
        "Sin City": 187,
        "Sin frenos": 77950,
        "Sucker Punch": 46738,
        "The italian job": 9654,
        "Tiburón": 289,
        "Todo a la vez en todas partes": 545611,
        "Toro": 340375,
        "V de Vendetta": 752,
        "Watchmen": 13183,
        "Wild Wild West": 8487,
        "A todo gas 1": 9799,
        "A todo gas 2": 9615,
        "Batman": 268,
        "Batman vuelve": 364,
        "Batman forever": 414,
        "Batman y Robin": 415,
        "Batman Begins": 272,
        "El caballero oscuro": 155,
        "El caballero oscuro, La leyenda renace": 49026,
        "Deadpool 1": 293660,
        "Deadpool 2": 383498,
        "Hell Boy 1": 1487,
        "Hellboy 2": 11253,
        "Ballerina": 1014545,
        "John Wick 1 Otro dia para matar": 245891,
        "John Wick 2 Pacto De Sangre": 324552,
        "John Wick 3 Parabellum": 458156,
        "Kill Bill vol1": 24,
        "Kill Bill vol2": 393,
        "La jungla de cristal 1": 562,
        "La jungla de cristal 2": 1573,
        "La jungla de cristal 3": 1877,
        "La jungla de cristal 4.0": 4607,
        "La Purga": 158015,
        "La Purga, la noche de las bestias": 158015,
        "Election": 316727,
        "La Primera Purga La Noche De Las Bestias": 442249,
        "Las Tortugas Ninja 1": 1497,
        "Las Tortugas Ninja 2 (El secreto de los mocos verdes)": 1498,
        "Las Tortugas Ninja 3 (Tortugas en El Tiempo)": 1499,
        "O11": 161,
        "O12": 163,
        "O13": 182,
        "Red 1": 39514,
        "Red 2": 109424,
        "Resident Evil": 103,
        "Resident Evil Apocalipsis": 4824,
        "Resident Evil Exticion": 77,
        "Spider Man 4 Lejos De Casa": 429617,
        "Spider Man 5 No Way Home": 634649,
        "The Amazing Spider-Man 1": 1930,
        "The Amazing Spider-Man 2": 102382,
        "Terminator 1": 218,
        "Terminator 2 - El juicio final": 280,
        "Venganza 1": 8681,
        "Venganza 2 Conexión Estambul Venganza": 82690,
        "Bienvenidos a Zombieland": 19908,
        "Zombieland Mata y Remata": 511987,
        "La comunidad del anillo": 120,
        "Las dos torres": 121,
        "El retorno del rey": 122,
        "El Hobbit": 49051,
        "Indiana Jones en busca del Arca Perdida": 85,
        "Indiana Jones y el Tempo Maldito": 87,
        "Indiana Jones y la última cruzada": 89,
        "La momia": 564,
        "El retorno de la momia": 49012,
        "El Rey Escorpión": 9306,
        "Tras el corazón verde": 9626,
        "La joya del Nilo": 9568,
        "Alien El Octavo Pasajero": 348,
        "Alien El Regreso": 679,
        "Prometheus": 70981,
        "El origen del planeta de los Simios": 61791,
        "El amanecer del planeta de los simios": 119450,
        "La guerra del planeta de los simios": 283995,
        "El planeta de los simios": 869,
        "Gremlins 1": 927,
        "Gremlins 2": 928,
        "Men in black 1": 607,
        "Men In Black 2": 834,
        "Men In Black 3": 41154,
        "Parque jurasico 1": 329,
        "Parque jurasico 2": 330,
        "Parque jurasico 3": 331,
        "Regreso al Futuro 1": 105,
        "Regreso al Futuro 2": 106,
        "Regreso al Futuro 3": 107,
        "La amenaza fantasma": 1893,
        "El ataque de los clones": 1894,
        "La Venganza de los Sith": 1895,
        "Rogue One Una historia de Star Wars": 330459,
        "La guerra de las galaxias": 11,
        "El imperio contraataca": 1891,
        "El retorno del Jedi": 1892,
        "El despertar de la Fuerza": 140607,
        "Los ultimos Jedi": 181808,
        "Ace Ventura 1 Detective De Mascotas": 3049,
        "Ace Ventura 2 Operacion Africa": 9273,
        "Agarralo Como Puedas 1": 32517,
        "Agarralo Como Puedas 2 y Medio": 36586,
        "Agarralo Como Puedas 3 y un tercio El insulto final": 36585,
        "Astérix y Obélix contra César": 10435,
        "Astérix y Obélix: Misión Cleopatra": 11296,
        "Aterriza como puedas 1": 813,
        "Aterriza como puedas 2": 12108,
        "El mundo es nuestro": 109720,
        "El Mundo Es Suyo": 516314,
        "Este chico es un demonio 1": 10874,
        "Este chico es un demonio 2": 36622,
        "Hora Punta 1": 2109,
        "Hora Punta 2": 2110,
        "Hora Punta 3": 5143,
        "Hot Shot": 951,
        "Hot Shots 2": 952,
        "Johnny English": 9486,
        "Johnny English Returns": 59048,
        "La Familia Addams 1": 2907,
        "La Familia Addams 2": 2758,
        "Loca academia de policia 1": 11362,
        "Loca academia de policia 2": 11463,
        "Loca academia de policia 3": 11590,
        "Loca academia de policia 4": 11624,
        "Loca Academia De Policia 5": 11723,
        "Loca academia de policia 6": 12134,
        "Loca Academia De Policia 7": 12140,
        "Los padres de ella": 1585,
        "Los padres de él": 1475,
        "Ellos son los padres": 38784,
        "Solo en casa 1": 1251,
        "Solo en casa 2, Perdido en Nueva York": 771,
        "Solo En Casa 3": 10712,
        "Astérix el Galo": 11986,
        "Astérix y Cleopatra": 11671,
        "Las doce pruebas de Astérix": 12228,
        "Astérix y la sorpresa del César": 11718,
        "Astérix en Bretaña": 11843,
        "Astérix y el golpe de menhir": 11961,
        "Astérix en América": 11782,
        "Astérix y los vikingos": 12136,
        "Asterix El Secreto De La Pocion Magica": 526019,
        "Asterix La residencia de los dioses": 291350,
        "Batman - under the Red Hood": 40662,
        "El hijo de Batman": 240417,
        "Batman vs. Robin": 307021,
        "Batman Mala Sangre": 366917,
        "Batman - La mascara del fantasma": 14919,
        "Batman del futuro - El retorno del Joker": 16234,
        "Batman Gotham a luz de gas": 482100,
        "Batman Guardian de Gotham": 13353,
        "Batman Ninja": 490132,
        "Batman Unlimited 01 - Instinto animal": 328830,
        "Batman Unlimited 02 - Maquinas vs. Monstruos": 393561,
        "Batman vs Las Tortugas Ninja": 567372,
        "Batman, Año Uno": 69735,
        "Batman, el regreso del Caballero Oscuro Part1": 123025,
        "Batman, el regreso del Caballero Oscuro Part2": 142061,
        "Deathstroke Caballeros y Dragones": 718320,
        "Escuadrón Suicida - Consecuencias infernales": 489431,
        "Superman Hijo Rojo": 618354,
        "Un pequeno Batman Navideño": 1139621,
        "101 Dalmatas": 12230,
        "Aladdin 1": 812,
        "Aladdin 2 - El Retorno de Jafar": 12429,
        "Aladdín 3 y el Rey de los ladrones": 13597,
        "Alicia en el País de las Maravillas": 12092,
        "Atlantis, El imperio perdido": 10865,
        "Blancanieves y los siete enanitos": 408,
        "El Emperador y sus Locuras": 11688,
        "El jorobado de Notre Dame": 10545,
        "El Libro De La Selva": 9502,
        "El planeta del tesoro": 9016,
        "El rey león": 8587,
        "El Zapatero y la Princesa": 41819,
        "Encanto": 568124,
        "Fantasia 1940": 5174,
        "Fantasia 2000": 4982,
        "Hercules": 11970,
        "Hermano oso": 10866,
        "La Bella y la Bestia": 10340,
        "La Cenicienta": 11224,
        "La sirenita": 10144,
        "Lilo & Stitch": 10186,
        "Merlín El Encantador": 11900,
        "Mulan": 10674,
        "Pesadilla antes de navidad": 9479,
        "Peter Pan": 10693,
        "Phineas and Ferb Star Wars": 284291,
        "Phineas y Ferb Candace contra el Universo": 714375,
        "Phineas y Ferb La pelicula A traves de la segunda dimension": 73245,
        "Phineas y Ferb Misión Marvel": 218765,
        "Pinocho": 10895,
        "Pocahontas": 10530,
        "Ralph Rompe Internet": 401478,
        "Rompe Ralph": 82690,
        "Tarzán": 87,
        "Tiana y el Sapo": 172391,
        "Vaiana": 277834,
        "Zootrópolis": 269149,
        "1 Gru, mi villano favorito": 20352,
        "2 Gru 2, mi villano favorito": 93456,
        "Gru 3 Mi Villano Favorito": 324852,
        "El Castillo Ambulante": 129,
        "El viaje de Chihiro": 199,
        "La princesa Mononoke": 128,
        "Mi Vecino Totoro": 8392,
        "Nicky, aprendiz de bruja": 16859,
        "Ponyo": 12429,
        "Tales From Earthsea": 11820,
        "Ice Age 1": 9530,
        "Ice Age 2 - El deshielo": 9527,
        "Ice Age 3 - El Origen De Los Dinosaurios": 9528,
        "Ice Age 4 - La formación de los continentes": 9529,
        "Ice Age 5 - El Gran  Cataclismo": 346685,
        "Scrat-tiempo de bellotasbien": 23075,
        "La Princesa Cisne": 19441,
        "La Princesa Cisne - El Secreto del Castillo": 19576,
        "Batman La LEGO": 351286,
        "La LEGO Pelicula 2": 450465,
        "La LEGO película 1": 137106,
        "Bichos": 9487,
        "Big Hero 6": 177572,
        "Brave": 62177,
        "Buscando a Dory": 127380,
        "Buscando a Nemo": 12,
        "Cars 1": 920,
        "Cars 2": 49013,
        "Cars 3": 260514,
        "Coco": 354912,
        "Del revés (Inside Out)": 150540,
        "Del revés 2": 1022789,
        "Enredados": 38757,
        "Frozen": 109445,
        "Los Increibles 1": 9806,
        "Los Increibles 2": 260513,
        "Luca": 588228,
        "Mounstruos S.A.": 585,
        "Mounstruos University": 62211,
        "Onward": 508439,
        "Ratatouille": 2062,
        "Red": 585083,
        "Soul": 508442,
        "Toy story 1": 862,
        "Toy Story 2": 863,
        "Toy Story 3": 10193,
        "Toy Story 4": 301528,
        "UP": 14160,
        "Wall-e": 10681,
        "El gato con botas El ultimo deseo": 315162,
        "El Gato Con Botas": 41785,
        "Shrek 1": 808,
        "Shrek 2": 809,
        "Shrek 3": 810,
        "Shrek 4, felices para siempre": 10192,
        "Spider-Man Un Nuevo Universo": 324857,
        "Spider-Man Cruzando el Multiverso": 569094,
        "Star Wars - Clone wars. Parte 1": 333339,
        "Star Wars - Clone wars. Parte 2": 333339,
        "12 Hombres sin piedad": 389,
        "A Ghost Story": 428493,
        "Amadeus": 279,
        "American history X": 73,
        "Atrapame si puedes": 640,
        "Babe el cerdito valiente": 9513,
        "Babylon": 615777,
        "Bugonia": 1216666,
        "Cadena perpetua": 278,
        "Camino": 17893,
        "Casper": 8839,
        "Crash": 1640,
        "Cruzando el limite": 51106,
        "El Aceite De La Vida": 11846,
        "El Buen Patron": 776513,
        "El callejon de las almas perdidas": 597208,
        "El Camino Una Pelicula De Breaking Bad": 585268,
        "El Golpe": 824,
        "El Guerrero Pacifico": 14352,
        "El hombre elefante": 11878,
        "El Maquinista": 4857,
        "El médico": 146198,
        "El niño con el pijama de rayas": 14574,
        "El perfume": 1427,
        "El señor de la guerra": 7268,
        "El show de Truman": 37165,
        "El tren de la vida": 8056,
        "El ultimo duelo": 617653,
        "EL vuelo": 87504,
        "En Busca De Bobby Fischer": 12497,
        "En busca de la felicidad": 1402,
        "En tierra de hombres": 9481,
        "Fahrenheit 451": 9553,
        "Forest Gump": 13,
        "Funny games": 10234,
        "Gracias por fumar": 2866,
        "Gran Torino": 13223,
        "Hachiko": 28178,
        "Horns": 116745,
        "Jack": 10515,
        "Joker": 475557,
        "La Carretera": 18279,
        "La escafandra de  la mariposa": 2013,
        "La familia Bélier": 283928,
        "La Guerra De Las Corrientes": 412023,
        "La invención de Hugo": 44826,
        "La lista de Schindler": 424,
        "La llave mágica": 11364,
        "La Mujer Papa 01": 27958,
        "La Mujer Papa 02": 27958,
        "La ola": 7735,
        "La terminal": 594,
        "La Vida es Bella": 637,
        "Lobo": 9662,
        "Los Fantasmas de Goya": 1488,
        "Loving Vincent": 398978,
        "Matilda": 10830,
        "Millium dollar baby": 70,
        "No es país para viejos": 6977,
        "Parasitos": 496243,
        "Patch Adams": 10314,
        "Pequeña Adios": 4771,
        "Piratas de Silicon Valley": 12705,
        "Rental Family (Familia De Alquiler)": 1198642,
        "Requiem por un Sueño": 641,
        "Solo Mia": 28723,
        "Sorda": 971360,
        "Trainspotting": 627,
        "Una historia casi divertida": 43923,
        "300": 1271,
        "Centurion": 30268,
        "El Reino de los Cielos": 1495,
        "Gladiator": 98,
        "Bohemian Rhapsody": 424694,
        "Cantando bajo la lluvia": 872,
        "El gran showman": 453395,
        "Grease": 621,
        "Heavy Metal": 11826,
        "Marypoppins": 433,
        "Moulin Rouge": 2044,
        "Sweeney Todd": 12107,
        "500 Dias Juntos": 19913,
        "Amelie": 194,
        "American Beauty": 14,
        "Amor inmortal": 10328,
        "Big Fish": 583,
        "Con derecho a roce": 50544,
        "Crazy, Stupid, Love": 50646,
        "Drácula": 6114,
        "Eduardo Manostijeras": 9802,
        "El diario de Bridget Jones 1": 634,
        "El diario de bridget jones 2 (Sobrevivire)": 9625,
        "El efecto mariposa": 1954,
        "El Gran Gatsby": 64682,
        "Ghost": 251,
        "Her": 152601,
        "La cruda realidad": 22804,
        "La forma del agua": 399055,
        "Lio Embarazoso": 4951,
        "Love actually": 508,
        "Ocho Apellidos Vascos": 242095,
        "Olvidate de mi": 38,
        "PD Te Quiero": 12778,
        "Titanic": 597,
        "127 horas": 44115,
        "Ahora me ves": 117251,
        "Bajocero": 646385,
        "Celda 211": 33273,
        "Cellular": 12154,
        "Cerdita": 802217,
        "Civil War": 929590,
        "Collateral": 54130,
        "Con la muerte en los talones": 488,
        "Conclave": 940521,
        "Contagio": 39538,
        "Culpable": 744275,
        "Dejame salir": 419430,
        "Durante La Tormenta": 505058,
        "El Bar": 412546,
        "El buen hijo": 10765,
        "El cabo del miedo 1962": 2043,
        "El cabo del miedo 1991": 1598,
        "El Cisne Negro": 44214,
        "El coleccionista de huesos": 9482,
        "El desconocido": 328425,
        "El fugitivo": 5503,
        "El Hoyo": 619264,
        "El Metodo": 14120,
        "El orfanato": 2992,
        "El truco final": 1124,
        "Enterrado": 26388,
        "Exam": 29917,
        "Fin": 109962,
        "Freeze Frame": 21108,
        "Grand Piano": 202575,
        "La Isla Minima": 283552,
        "La mano que mece la cuna": 10477,
        "La piel que habito": 63311,
        "La Sustancia": 933260,
        "La Trampa": 945961,
        "Los pájaros": 571,
        "Los renglones torcidos de Dios": 836173,
        "Memento": 77,
        "Mientras duermes": 76544,
        "Nº23": 3594,
        "Open de Windows": 158013,
        "Origen": 27205,
        "Perdida": 210577,
        "Pieles": 433364,
        "Posesion": 10320,
        "Premonición": 7555,
        "Psicosis": 539,
        "Que Dios nos perdone": 381678,
        "Retratos de una obsesión": 11052,
        "Searching": 489991,
        "Seduciendo a un extraño": 2253,
        "Seven": 807,
        "Shutter Island": 11324,
        "Sin identidad": 72449,
        "Tarde para la ira": 393963,
        "Tenet": 577922,
        "Tesis": 705,
        "Tiempo": 707886,
        "Toc Toc": 465893,
        "Un ciudadano ejemplar": 22803,
        "Vértigo": 426,
        "Última llamada": 1817,
        "El silencio de los corderos": 274,
        "Hannibal": 9740,
        "Saw 1": 176,
        "Saw 2": 215,
        "Saw 3": 10214,
        "Saw 4": 11333,
        "Saw 5": 12519,
        "Saw 6": 21626,
        "Saw 7": 41439,
        "Saw 8": 282848,
        "Barbarian": 842544,
        "Destino final": 9532,
        "El exorcista": 2301,
        "El grito": 11116,
        "El Hombre Invisible": 570670,
        "El juego del mal": 542223,
        "El resplandor": 694,
        "El sexto sentido": 745,
        "El último escalón": 10764,
        "Frágiles": 10696,
        "Gothika": 2831,
        "Habitación 1408": 3021,
        "Heretic": 1214532,
        "La abuela": 729227,
        "La casa de cera": 10066,
        "La Hermanastra Fea": 123456,
        "La mujer de Negro": 77869,
        "La profecía 666": 10560,
        "Lo que la verdad esconde": 11359,
        "Los Pecadores (Sinners)": 1222222,
        "Nosotros": 527641,
        "The Faculty": 10153,
        "The Ring": 503,
        "Train to Busan": 396535,
        "Un lugar tranquilo 2": 522444,
        "REC 1": 8329,
        "REC 2": 26815,
        "REC 3": 80271,
        "REC 4": 222921,
    }

    total = len(movies_list)
    print(f"Total películas a procesar: {total}")
    
    processed_movies = []
    ambiguous_report = []
    not_found_report = []
    
    for idx, movie in enumerate(movies_list):
        raw_title = movie["raw_title"]
        cleaned_title = clean_movie_title(raw_title)
        
        # Usar representación segura al imprimir en consola para evitar fallos de codificación
        print(f"[{idx+1}/{total}] Procesando '{raw_title.encode('utf-8', errors='ignore').decode()}' (buscando como '{cleaned_title.encode('utf-8', errors='ignore').decode()}')...")
        
        tmdb_id = direct_tmdb_ids.get(cleaned_title)
        results = []
        
        if not tmdb_id:
            cache_key = cleaned_title.lower()
            if cache_key in results_cache:
                results = results_cache[cache_key]
            else:
                results = query_tmdb_search(cleaned_title)
                results_cache[cache_key] = results
                time.sleep(0.15)
                
            if results:
                if len(results) > 1:
                    ambiguous_report.append({
                        "raw_title": raw_title,
                        "cleaned_title": cleaned_title,
                        "category": movie["category"],
                        "subCategory": movie["subCategory"],
                        "matches": [{"title": r.get("title"), "id": r.get("id"), "release_date": r.get("release_date"), "popularity": r.get("popularity")} for r in results[:4]]
                    })
                selected = sorted(results, key=lambda x: x.get('popularity', 0), reverse=True)[0]
                tmdb_id = selected['id']
            else:
                not_found_report.append({
                    "raw_title": raw_title,
                    "cleaned_title": cleaned_title,
                    "category": movie["category"],
                    "subCategory": movie["subCategory"]
                })
                processed_movies.append({
                    "title": raw_title,
                    "category": movie["category"],
                    "subCategory": movie["subCategory"],
                    "director": "Desconocido",
                    "year": 2000,
                    "cast": [],
                    "overview": "Información no disponible.",
                    "poster": "./no-poster.png",
                    "folderPath": movie["folderPath"],
                    "tmdbId": None
                })
                continue
                
        details = query_tmdb_details(tmdb_id)
        if details:
            release_date = details.get('release_date', '')
            year = 2000
            if release_date:
                match_year = re.match(r'^(\d{4})', release_date)
                if match_year:
                    year = int(match_year.group(1))
                    
            credits = details.get('credits', {})
            crew = credits.get('crew', [])
            directors = [member.get('name') for member in crew if member.get('job') == 'Director']
            director = directors[0] if directors else "Desconocido"
            
            cast_list = credits.get('cast', [])
            cast = [actor.get('name') for actor in cast_list[:3]]
            
            overview = details.get('overview', 'Sin sinopsis disponible.')
            if not overview:
                overview = "Sin sinopsis disponible."
                
            poster_path = details.get('poster_path')
            local_poster_file = "no-poster.png"
            if poster_path:
                image_url = f"https://image.tmdb.org/t/p/w500{poster_path}"
                slug = slugify(cleaned_title)
                poster_filename = f"{slug}.webp"
                dest_path = os.path.join(POSTERS_DIR, poster_filename)
                
                if os.path.exists(dest_path):
                    local_poster_file = f"./posters/{poster_filename}"
                else:
                    success = download_image(image_url, dest_path)
                    if success:
                        local_poster_file = f"./posters/{poster_filename}"
                    else:
                        local_poster_file = image_url
                    time.sleep(0.1)
                    
            processed_movies.append({
                "title": details.get('title', raw_title),
                "originalTitle": details.get('original_title', ''),
                "category": movie["category"],
                "subCategory": movie["subCategory"],
                "director": director,
                "year": year,
                "cast": cast,
                "overview": overview,
                "poster": local_poster_file,
                "folderPath": movie["folderPath"],
                "tmdbId": tmdb_id
            })
        else:
            not_found_report.append({
                "raw_title": raw_title,
                "cleaned_title": cleaned_title,
                "category": movie["category"],
                "subCategory": movie["subCategory"]
            })
            processed_movies.append({
                "title": raw_title,
                "category": movie["category"],
                "subCategory": movie["subCategory"],
                "director": "Desconocido",
                "year": 2000,
                "cast": [],
                "overview": "Información no disponible.",
                "poster": "./no-poster.png",
                "folderPath": movie["folderPath"],
                "tmdbId": None
            })
            
    assets_dir = os.path.dirname(MOVIES_JS_PATH)
    if not os.path.exists(assets_dir):
        os.makedirs(assets_dir)
        
    js_content = f"// Base de datos de DVDs generada automáticamente\nwindow.movieData = {json.dumps(processed_movies, indent=4, ensure_ascii=False)};\n"
    with open(MOVIES_JS_PATH, 'w', encoding='utf-8') as f:
        f.write(js_content)
        
    print("\n--- RESUMEN DEL CRAWLER ---")
    print(f"Total procesadas: {len(processed_movies)}")
    print(f"No encontradas: {len(not_found_report)}")
    print(f"Ambiguas: {len(ambiguous_report)}")
    
    with open(os.path.join(WORKSPACE_DIR, "crawler_report.json"), 'w', encoding='utf-8') as f:
        json.dump({
            "not_found": not_found_report,
            "ambiguous": ambiguous_report
        }, f, indent=4, ensure_ascii=False)
        
    print("Reportes detallados guardados en crawler_report.json")

if __name__ == "__main__":
    main()
