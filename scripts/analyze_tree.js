const fs = require('fs');
const moviesFile = 'assets/movies.js';

let content = fs.readFileSync(moviesFile, 'utf8');
const match = content.match(/window\.movieData = (\[[\s\S]*\]);/);
if (!match) process.exit(1);

const movies = JSON.parse(match[1]);

// Files from user's tree:
const treeText = `
19 17.avi
Abierto hasta el Amanecer.avi
Acero Puro.avi
Alien vs Predator.avi
Armageddon.avi
Battle Royale.avi
Bullet Train.avi
Constantine.avi
Daredevil.avi
Deadpool Y Lobezno.mp4
Death Race.avi
Deja Vu.avi
Django.avi
Doctor Extrage.avi
El beso del Drag¾n.avi
El Escuadron Suicida.avi
El Especialista (The Fall Guy).mp4
El Ultimo Gran Heroe.avi
Free Guy.avi
Guerra mundial Z.avi
Guns Akimbo.avi
Hardcore Henry.avi
Infierno azul.avi
Invasi¾n a la tierra.avi
K19.avi
King Kong.avi
Kung Fury.avi
La liga de los hombres extraordinarios.avi
Malditos Bastardos.avi
Origenes Secretos.avi
Pasajero oculto.avi
Peque±os Guerreros.avi
Pokemon Detective Pikachu.avi
Power Rangers.avi
Pulp Fiction.avi
Shaft.avi
Shazam.avi
Sin City.avi
Sin frenos.avi
Sucker Punch.avi
The italian job.avi
Tibur¾n.avi
Todo a la vez en todas partes.avi
Toro.avi
V de Vendetta.avi
Watchmen.avi
Wild Wild West.avi
A todo gas 1.avi
A todo gas 2.avi
1 Batman.avi
2 Batman vuelve.avi
3 Batman forever.avi
4 Batman y Robin.avi
5 Batman Begins.avi
6 El caballero oscuro.avi
7 El caballero oscuro, La leyenda renace.avi
Deadpool 1.avi
Deadpool 2.avi
Hell Boy 1.avi
Hellboy 2.avi
01 007 contra el Dr No.avi
02 Desde Rusia Con Amor.avi
03 Goldfinger.avi
04 Operacion Trueno.avi
05 Solo se vive dos veces.avi
06 007 Al Servicio Secreto De Su Majestad.avi
07 Diamantes Para La Eternidad.avi
08 Vive Y Deja Morir.avi
09 El Hombre De La Pistola De Oro.avi
10 La Espia Que Me Amo.avi
11 Moonraker.avi
12 S¾lo para sus ojos.avi
13 Octopussy.avi
14 Panorama para matar.avi
15 Alta tensi¾n.avi
16 Licencia Para Matar.avi
16 Nunca digas nunca jamßs.avi
17 Goldeneye.avi
18 El ma±ana nunca muere.avi
19 El mundo nunca es suficiente.AVI
20 Muere otro dÝa.avi
21 Casino Royale.avi
22 Quantum of solace.avi
23 Skyfall.avi
24 Spectre.avi
25 Sin Tiempo Para Morir.avi
4 Ballerina.mp4
John Wick 1 Otro dia para matar.avi
John Wick 2 Pacto De Sangre.avi
John Wick 3 Parabellum.avi
Kill Bill vol1.avi
Kill Bill vol2.avi
La jungla de cristal 1.avi
La jungla de cristal 2.avi
La jungla de cristal 3.avi
La jungla de cristal 4.0.avi
1 La Purga.avi
2 La Purga, la noche de las bestias.avi
3 Election.avi
4 La Primera Purga La Noche De Las Bestias.avi
1 Pitch Black.avi
2 Las cronicas de Ridicck.avi
Las Tortugas Ninja 1.avi
Las Tortugas Ninja 2 (El secreto de los mocos verdes).avi
Las Tortugas Ninja 3 (Tortugas en El Tiempo).avi
O11.avi
O12.avi
O13.avi
Red 1.avi
Red 2.avi
1 Resident Evil.avi
2 Resident Evil Apocalipsis.avi
3 Resident Evil Exticion.avi
Spider Man 4 Lejos De Casa.avi
Spider Man 5 No Way Home.avi
The Amazing Spider-Man 1.avi
The Amazing Spider-Man 2.avi
Terminator 1.avi
Terminator 2 - El juicio final.avi
Venganza 1.avi
Venganza 2 Conexi¾n Estambul Venganza.avi
Bienvenidos a Zombieland.avi
Zombieland Mata y Remata.avi
Avatar.avi
Conan el Barbaro.avi
Dungeons and Dragons Honor entre ladrones.avi
El Laberinto Del Fauno.avi
Hook (El capitßn Garfio).avi
Jumanji.avi
Las aventuras de Tintin El secreto del Unicornio.avi
Los Goonies.avi
Los Juegos Del Hambre.avi
Nßufrago.avi
Piratas del Caribe.avi
Ready Player One.avi
Seis dÝas y siete noches.avi
Stardust.avi
The Rocketeer.avi
Van Helsing.avi
1 La comunidad del anillo.avi
2 Las dos torres.avi
3 El retorno del rey.avi
El Hobbit.avi
Indiana Jones en busca del Arca Perdida.avi
Indiana Jones y el Tempo Maldito.avi
Indiana Jones y la ·ltima cruzada.avi
1 La momia.avi
2 El retorno de la momia.avi
El Rey Escorpi¾n.avi
1 Tras el coraz¾n verde.avi
2 La joya del Nilo.avi
12 monos.avi
2001 Odisea en el espacio.avi
Arack Attack.avi
Deep Impact.avi
Desafio Total.avi
Distrito 9.avi
DUNE 1.avi
DUNE 2.mp4
El Hombre sin Sombra.avi
El quinto elemento.avi
ET.avi
Frankenstein (1994).avi
Godzilla.avi
Hijo de los hombres.avi
I Am Mother.avi
In Time.avi
Independence day.avi
Interstellar.avi
La Isla.avi
La Llegada.avi
La mosca.avi
La naranja mecanica.avi
Looper.avi
Los sustitutos.avi
Mars Attacks.avi
MatriX.avi
Mickey 17.mkv
Moon.avi
No mires arriba (Dont Look Up).avi
Passengers.avi
Stargate.avi
The Creator.mp4
Yo, robot.avi
1 Alien El Octavo Pasajero.avi
2 Alien El Regreso.avi
Prometheus.avi
1 El origen del planeta de los Simios.avi
2 El amanecer del planeta de los simios.avi
3 La guerra del planeta de los simios.avi
4 El planeta de los simios.avi
Gremlins 1.avi
Gremlins 2.avi
Men in black 1.avi
Men In Black 2.avi
Men In Black 3.avi
Parque jurasico 1.avi
Parque jurasico 2.avi
Parque jurasico 3.avi
Regreso al Futuro 1.avi
Regreso al Futuro 2.avi
Regreso al Futuro 3.avi
1 La amenaza fantasma.avi
2 El ataque de los clones.avi
3 La Venganza de los Sith.avi
3 Rogue One Una historia de Star Wars.avi
4 La guerra de las galaxias.avi
5 El imperio contraataca.avi
6 El retorno del Jedi.avi
7 El despertar de la Fuerza.avi
8 Los ultimos Jedi.avi
3 Bodas de mßs.avi
40 dias y 40 noches.avi
Airbag.avi
Al diablo con el diablo.avi
Amigos.avi
Bean.avi
Beetlejueice.avi
Big.AVI
Campeones.avi
Casi leyendas.avi
Cero en conducta.avi
Como acabar con tu jefe.avi
Como Dios.avi
Con faldas y a lo loco.avi
Criaturas feroces.avi
Di que si.avi
Dick y Jane, Ladrones de risa.avi
Dios mio pero que te hemos hecho.avi
Dos tontos muy tontos.avi
DUPLEX.avi
El a±o de la Garrapata.avi
El Gran Vazquez.avi
El hombre mosca.avi
EL jovencito Frankenstein.avi
El milagro de P. Tinto.avi
El mundo estß loco, loco, loco.avi
George de la Jungla.avi
Jojo Rabbit.avi
Kiki, el amor se hace.avi
La Cortina de Humo.avi
La fiesta de las salchichas.avi
La mßscara.avi
La proposici¾n.avi
La vida de Brian.avi
Little Nicky.avi
Lo que hacemos en las Sombras.avi
Los caballeros de la mesa cuadrada y sus locos seguidores.avi
Los cazafantasmas.avi
Los dioses deben estar locos.avi
Los Picapiedra.avi
Los Pinguinos Del Sr. Poper.avi
Manolito Gafotas.avi
Mentiroso compulsivo.avi
Mi gran noche.avi
Mrs Doubtfire.avi
Padre No Hay Mas Que Uno.avi
Perfectos Desconocidos.avi
Poli De GuarderÝa.avi
Quien Esta Matando a Los Monecos.avi
Radio Encubierta.avi
Ratas A La Carrera.avi
Rebobine, por favor.avi
Resacon en Las Vegas.avi
Rey Gitano.avi
Scott Pilgrim Contra El Mundo.avi
Super Empollonas.avi
Super quien.avi
Superlopez.avi
Tu madre se ha comido a mi perro.avi
Un padre en apuros.avi
Un par de seductores.avi
Un ratoncito duro de roer.avi
Una Pandilla de Pillos.avi
Una Serie de Catastroficas Desdichas.avi
Una terapia peligrosa.avi
Vivir rodando.avi
Zombie Party.avi
┐Colega donde mi coche.avi
Ace Ventura 1 Detective De Mascotas.avi
Ace Ventura 2 Operacion Africa.avi
Agarralo Como Puedas 1.avi
Agarralo Como Puedas 2 y Medio.avi
Agarralo Como Puedas 3 y un tercio El insulto final.avi
AstÚrix y ObÚlix 1 - Contra CÚsar.avi
AstÚrix y ObÚlix 2 - Misi¾n Cleopatra.avi
Aterriza como puedas 1.avi
Aterriza como puedas 2.avi
El mundo es nuestro.avi
El Mundo Es Suyo.avi
Este chico es un demonio 1.avi
Este chico es un demonio 2.avi
Hora Punta 1.avi
Hora Punta 2.avi
Hora Punta 3.avi
Hot Shot.avi
Hot Shots 2.avi
1 Johnny English.avi
2 Johnny English Returns.avi
La Familia Addams 1.avi
La Familia Addams 2.avi
Loca academia de policia 1.avi
Loca academia de policia 2.avi
Loca academia de policia 3.avi
Loca academia de policia 4.avi
Loca Academia De Policia 5.avi
Loca academia de policia 6.avi
Loca Academia De Policia 7.mpg
1 Los padres de ella.avi
2 Los padres de Úl.avi
3 Ellos son los padres.avi
Solo en casa 1.avi
Solo en casa 2, Perdido en Nueva York.avi
Solo En Casa 3.avi
Anastasia.avi
Arrugas.avi
Balto, la leyenda del perro esquimal.avi
Bobs Burgers La Pelicula.avi
Canta.avi
Capitan Calzoncillos.avi
Capitßn Harlock.avi
Carlitos y Snoopy.avi
Chicken run, evasion en la granja.avi
Ciguenias.avi
Como entrenar a tu Drag¾n.avi
Donde esta Anne Frank.avi
El gigante de hierro.avi
El guardian de las palabras.avi
El Malvado Zorro Feroz.avi
El Principe de Egipto.avi
En busca del valle encantado.avi
Flow.mp4
Heavy Metal.avi
HormigaZ [ AntZ].avi
Hotel Transilvania.avi
Klaus.mp4
Kubo y las dos cuerdas mßgicas.avi
La Espada Magica.avi
La novia cadaver.avi
La oveja Shaun.avi
La ruta hacÝa El Dorado.avi
La tortuga roja.avi
La Vida De Calabacin.avi
Las guerreras K-pop.mp4
Lorax En Busca De La Trufula Perdida.avi
Los Mitchell Contra Las Maquinas.avi
Los Mundos De Coraline.avi
Los Rugrats.avi
Los Simpson.avi
Los Telenecos En La Isla Del Tesoro.avi
Los tipos malos.avi
Megamind.avi
Mortadelo y Filem¾n contra Jimmy el Cachondo.avi
Numero 9.avi
Persepolis.avi
Piratas.avi
Planet 51.avi
Pulgarcita.avi
Rango.avi
Ratonpolis.avi
Robot Salvaje.mp4
Space Jam Nuevas leyendas.avi
Space Jam.avi
Spirit El Corcel Indomable.avi
Tadeo Jones.avi
Teen Titans Go La Pelicula.avi
The Super Mario Bros Movie.avi
TITAN S.A..avi
Wolfwalkers.avi
Your Name.avi
┐Quien enga±¾ a Roger Rabbit.avi
Animatrix.avi
Capitßn Harlock La Arcadia de mi juventud.avi
Cowboy Bebop La PelÝcula.avi
Interstella 5555.avi
1 AstÚrix El Galo.avi
2 AstÚrix y Cleopatra.avi
3 AstÚrix Y Obelix - Las 12 Pruebas.avi
4 AstÚrix y la sorpresa del CÚsar.avi
5 AstÚrix En Breta±a.avi
6 AstÚrix El Golpe de Menhir.avi
7 AstÚrix En AmÚrica.avi
8 AstÚrix Y Los Vikingos.avi
Asterix El Secreto De La Pocion Magica.avi
Asterix La residencia de los dioses.avi
1 Batman - under the Red Hood.avi
2 El hijo de Batman.avi
3 Batman vs. Robin.avi
4 Batman Mala Sangre.avi
Batman - La mascara del fantasma.avi
Batman del futuro - El retorno del Joker.avi
Batman Gotham a luz de gas.avi
Batman Guardian de Gotham.avi
Batman Ninja.avi
Batman Unlimited 01 - Instinto animal.avi
Batman Unlimited 02 - Maquinas vs. Monstruos.avi
Batman vs Las Tortugas Ninja.avi
Batman, A±o Uno.avi
Batman, el regreso del Caballero Oscuro Part1.avi
Batman, el regreso del Caballero Oscuro Part2.avi
Deathstroke Caballeros y Dragones.avi
Escuadr¾n Suicida - Consecuencias infernales.avi
Superman Hijo Rojo.avi
Un pequeno Batman Navide±o.mp4
101 Dalmatas.avi
Aladdin 1.avi
Aladdin 2 - El Retorno de Jafar.avi
AladdÝn 3 y el Rey de los ladrones.avi
Alicia en el PaÝs de las Maravillas.avi
Atlantis, El imperio perdido.avi
Blancanieves y los siete enanitos.avi
El Emperador y sus Locuras.avi
El jorobado de Notre Dame.avi
El Libro De La Selva.avi
El planeta del tesoro.avi
El rey le¾n.avi
El Zapatero y la Princesa.avi
Encanto.avi
Fantasia 1940.avi
Fantasia 2000.avi
Hercules.avi
Hermano oso.avi
La Bella y la Bestia.avi
La Cenicienta.avi
La sirenita.avi
Lilo & Stitch.avi
MerlÝn El Encantador.avi
Mulan.avi
Pesadilla antes de navidad.avi
Peter Pan.avi
Phineas and Ferb Star Wars.avi
Phineas y Ferb Candace contra el Universo.avi
Phineas y Ferb La pelicula A traves de la segunda dimension.avi
Phineas y Ferb Misi¾n Marvel.avi
Pinocho.avi
Pocahontas.avi
Ralph Rompe Internet.avi
Rompe Ralph.avi
Tarzßn.avi
Tiana y el Sapo.avi
Vaiana.avi
Zootr¾polis.avi
1 Gru, mi villano favorito.avi
2 Gru 2, mi villano favorito.avi
Gru 3 Mi Villano Favorito.avi
El Castillo Ambulante.avi
El viaje de Chihiro.avi
La princesa Mononoke.avi
Mi Vecino Totoro.avi
Nicky, aprendiz de bruja.avi
Ponyo.avi
Tales From Earthsea.avi
Ice Age 1.avi
Ice Age 2 - El deshielo.avi
Ice Age 3 - El Origen De Los Dinosaurios.avi
Ice Age 4 - La formaci¾n de los continentes.avi
Ice Age 5 - El Gran  Cataclismo.avi
Scrat-tiempo de bellotasbien.avi
1 La Princesa Cisne.avi
2 La Princesa Cisne - El Secreto del Castillo.avi
Batman La LEGO.avi
La LEGO Pelicula 2.avi
La LEGO pelÝcula 1.avi
Bichos.avi
Big Hero 6.avi
Brave.avi
Buscando a Dory.avi
Buscando a Nemo.avi
Cars 1.avi
Cars 2.avi
Cars 3.avi
Coco.avi
Del revÚs (Inside Out).avi
Del revÚs 2.avi
Enredados.avi
Frozen.avi
Los Increibles 1.avi
Los Increibles 2.avi
Luca.avi
Mounstruos S.A..avi
Mounstruos University.avi
Onward.avi
Ratatouille.avi
Red.avi
Soul.avi
Toy story 1.avi
Toy Story 2.avi
Toy Story 3.avi
Toy Story 4.avi
UP.AVI
Wall-e.avi
El gato con botas El ultimo deseo.avi
El Gato Con Botas.avi
Shrek 1.avi
Shrek 2.avi
Shrek 3.avi
Shrek 4, felices para siempre.avi
1 Spider-Man Un Nuevo Universo.avi
2 Spider-Man Cruzando el Multiverso.mkv
Star Wars - Clone wars. Parte 1.avi
Star Wars - Clone wars. Parte 2.avi
12 Hombres sin piedad.avi
A Ghost Story.avi
Amadeus.avi
American history X.avi
Atrapame si puedes.avi
Babe el cerdito valiente.avi
Babylon.avi
Bugonia.mp4
Cadena perpetua.avi
Camino.avi
Casper.avi
Crash.avi
Cruzando el limite.avi
El Aceite De La Vida.avi
El Buen Patron.avi
El callejon de las almas perdidas.avi
El Camino Una Pelicula De Breaking Bad.avi
El Golpe.avi
El Guerrero Pacifico.avi
El hombre elefante.avi
El Maquinista.avi
El mÚdico.avi
El ni±o con el pijama de rayas.avi
El perfume.avi
El se±or de la guerra.avi
El show de Truman.avi
El tren de la vida.avi
El ultimo duelo.avi
EL vuelo.avi
En Busca De Bobby Fischer.avi
En busca de la felicidad.avi
En tierra de hombres.avi
Fahrenheit 451.avi
Forest Gump.avi
Funny games.avi
Gracias por fumar.avi
Gran Torino.avi
Hachiko.avi
Horns.avi
Jack.avi
Joker.avi
La Carretera.avi
La escafandra de  la mariposa.avi
La familia BÚlier.avi
La Guerra De Las Corrientes.avi
La invenci¾n de Hugo.avi
La lista de Schindler.avi
La llave mßgica.avi
La Mujer Papa 01.avi
La Mujer Papa 02.avi
La ola.avi
La terminal.avi
La Vida es Bella.avi
Lobo.avi
Los Fantasmas de Goya.avi
Loving Vincent.avi
Matilda.avi
Millium dollar baby.avi
No es paÝs para viejos.avi
Parasitos.avi
Patch Adams.avi
Peque±a Adios.avi
Piratas de Silicon Valley.avi
Rental Family (Familia De Alquiler).mp4
Requiem por un Sue±o.avi
Solo Mia.avi
Sorda.mp4
Trainspotting.avi
Una historia casi divertida.avi
300.avi
Centurion.avi
El Reino de los Cielos.avi
Gladiator.avi
Bohemian Rhapsody.avi
Cantando bajo la lluvia.avi
El gran showman.avi
Grease.avi
Heavy Metal.mp4
Marypoppins.avi
Moulin Rouge.avi
Sweeney Todd.avi
500 Dias Juntos.avi
Amelie.avi
American Beauty.avi
Amor inmortal.avi
Big Fish.avi
Con derecho a roce.avi
Crazy, Stupid, Love.avi
Drßcula.avi
Eduardo Manostijeras.avi
El diario de Bridget Jones 1.avi
El diario de bridget jones 2 (Sobrevivire).avi
El efecto mariposa.avi
El Gran Gatsby.avi
Ghost.avi
Her.avi
La cruda realidad.avi
La forma del agua.avi
Lio Embarazoso.avi
Love actually.avi
Ocho Apellidos Vascos.avi
Olvidate de mi.avi
PD Te Quiero.avi
Titanic.avi
127 horas.avi
Ahora me ves.avi
Bajocero.avi
Celda 211.avi
Cellular.avi
Cerdita.avi
Civil War.mp4
Collateral.avi
Con la muerte en los talones.avi
Conclave.mp4
Contagio.avi
Culpable.avi
Dejame salir.avi
Durante La Tormenta.avi
El Bar.avi
El buen hijo.avi
El cabo del miedo 1962.avi
El cabo del miedo 1991.avi
El Cisne Negro.avi
El coleccionista de huesos.avi
El desconocido.avi
El fugitivo.avi
El Hoyo.avi
El Metodo.avi
El orfanato.AVI
El truco final.avi
Enterrado.avi
Exam.avi
Fin.avi
Freeze Frame.avi
Grand Piano.avi
La Isla Minima.avi
La mano que mece la cuna.avi
La piel que habito.avi
La Sustancia.mp4
La Trampa.mp4
Los pßjaros.avi
Los renglones torcidos de Dios.avi
Memento.avi
Mientras duermes.avi
N║23.avi
Open de Windows.avi
Origen.avi
Perdida.avi
Pieles.avi
Posesion.avi
Premonici¾n.avi
Psicosis.avi
Que Dios nos perdone.avi
Retratos de una obsesi¾n.avi
Searching.avi
Seduciendo a un extra±o.avi
Seven.avi
Shutter Island.avi
Sin identidad.avi
Tarde para la ira.avi
Tenet.avi
Tesis.avi
Tiempo.avi
Toc Toc.avi
Un ciudadano ejemplar.avi
VÚrtigo.avi
┌ltima llamada.avi
El silencio de los corderos.avi
Hannibal.avi
Saw 1.avi
Saw 2.avi
Saw 3.avi
Saw 4.avi
Saw 5.avi
Saw 6.avi
Saw 7.avi
Saw 8.avi
Barbarian.avi
Destino final.avi
El exorcista.avi
El grito.AVI
El Hombre Invisible.avi
El juego del mal.avi
El resplandor.avi
El sexto sentido.avi
El ·ltimo escalon.avi
Frßgiles.avi
Gothika.avi
Habitaci¾n 1408.avi
Heretic.mp4
La abuela.avi
La casa de cera.avi
La Hermanastra Fea.mp4
La mujer de Negro.avi
La profecÝa 666.avi
Lo que la verdad esconde.avi
Los Pecadores (Sinners).mp4
Nosotros.avi
The Faculty.avi
The Ring.avi
Train to Busan.avi
Un lugar tranquilo 2.avi
28 DÝas despuÚs.mp4
28 Semanas DespuÚs.mp4
REC 1.avi
REC 2.avi
REC 3.avi
REC 4.avi
`;

const fileNames = treeText.trim().split('\n').map(l => l.trim()).filter(l => l);

const existingMoviesSet = new Set(movies.map(m => m.title.toLowerCase()));

// Find what's in the text list but not in movies.js
const missingFromJs = [];
const dbTitlesStr = movies.map(m => m.title.toLowerCase() + " || " + (m.originalTitle || '').toLowerCase() + " || " + (m.folderPath || '').toLowerCase()).join("---");

for (let name of fileNames) {
    const cleanName = name.replace(/\.(avi|mp4|mkv|mpg)$/i, '').trim();
    const cleanLower = cleanName.toLowerCase();
    
    // Exact match test
    if (!dbTitlesStr.includes(cleanLower)) {
        // also try some basic normalization
        missingFromJs.push(name);
    }
}

console.log("== Missing in movies.js compared to tree ==");
console.log(missingFromJs.join('\n'));
