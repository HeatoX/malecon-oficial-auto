"""
CANCIONERO INÉDITO DE MALECÓN + MATERIA PRIMA DEL COMPOSITOR
=============================================================
Reglas de este cancionero (para que NINGUNA canción se parezca a otra):
- Cada canción cuenta UNA historia concreta y distinta (no "sol, mar y corazón").
- Cada una tiene un narrador, un momento del día y un recurso de gancho diferentes.
- Prohibidas las muletillas que repetían las primeras canciones:
  corazón, alma, bendición, brisa, "malecón" dentro de la letra, "vida bonita".
- Formato fijo para que YuE cante TODO sin recortes (límite ZeroGPU):
  verso 4 líneas · pre-coro 2 · coro 4 · verso 4 · coro · solo · puente 2 · outro 2,
  líneas cortas (<= 32 caracteres).
"""

# ─────────────────────────────────────────────────────────────────────
# 0. SELLO VOCAL INMUTABLE + REGLA DE ORO DE MALECÓN: ESTILO DE PLAYA ACÚSTICO
#    TEMPO PLAYERO BOUNCY: 112–116 BPM (DEFAULT 114 BPM). CERO RICKY MARTIN, CERO GRITOS
# ─────────────────────────────────────────────────────────────────────
MIN_MALECON_BPM = 110
BANNED_MALECON_STYLES = [
    "bossa", "bossa-nova", "balada", "ballad", "slow", "lento", "rimshot",
    "fingerpicking", "delicate", "walking bassline", "soft", "melancholy", "triste",
    "ranchera", "mariachi", "norteño", "corrido", "polka", "charango", "screaming", "shouting",
    "ricky martin", "latin dance pop", "electronic", "brass", "heavy trumpets"
]

MALECON_VOCAL_SIGNATURE = (
    "charismatic warm melodic male Latin lead vocalist singing in Spanish with clear articulate vocal enunciation, "
    "singing every word and phrase completely to the end, natural expressive phrasing, "
    "passionate relaxed beach delivery (signature voice of Malecón, style of Camilo, Pedro Capó - Calma Acoustic, and Jack Johnson), "
    "sweet soft melodic backing vocal harmonies in delicate 3rd intervals on chorus, singing actual words gently in harmony, "
    "absolutely NO random screaming, NO spoken yelling, NO nonsense syllable shouts (no 'upa', no 'lala', no 'yaya'), "
    "pure tuned pitch-perfect vocal harmonies, pristine organic beach acoustic studio production with sunny barefoot beach warmth"
)

MALECON_GROOVE_STYLES = {
    "fiesta_playera_tropical": {
        "name": "Fiesta Playera Tropical (112 BPM | Bouncy Latin Acoustic Pop)",
        "bpm_range": (110, 114),
        "default_bpm": 112,
        "keys": ["D Major", "A Major", "G Major"],
        "instrumentation": (
            "bouncy syncopated wooden rimshot and punchy acoustic kick, fast driving shaker and joyful organic handclaps, "
            "bouncy playful acoustic bassline, energetic percussive nylon guitar strumming with fun palm-mutes, "
            "cheerful sunny ukulele riffs, lush tight 2-part acoustic vocal harmonies on chorus in sweet thirds, "
            "beach party vibes, catchy sing-along hook, "
            "no shouting ad-libs, no screaming, no yelling, no discordance, no slow folk, no heavy brass, no synth, no dance beat"
        )
    },
    "surf_pop_playero": {
        "name": "Sunshine Beach Pop Playero (Fórmula Vitamina Sol & Pedro Capó)",
        "bpm_range": (108, 112),
        "default_bpm": 110,
        "keys": ["D Major", "A Major", "G Major"],
        "instrumentation": (
            "breezy acoustic nylon-string guitar strumming, cheerful tropical ukulele melody and sweet riffs, "
            "gentle relaxed acoustic kick drum and warm cajón, soft tambourine and light organic handclaps, "
            "smooth warm acoustic bassline with carefree beach bounce, sunny ocean breeze barefoot beach vibes, "
            "no heavy brass, no trumpets, no synthesizers, no electronic dance beat, no ricky martin style"
        )
    },
    "ukelele_playero_sol": {
        "name": "Pop Playero con Ukelele Protagonista (Estilo Vitamina Sol & Jack Johnson)",
        "bpm_range": (108, 114),
        "default_bpm": 110,
        "keys": ["D Major", "G Major", "A Major", "C Major"],
        "instrumentation": (
            "prominent sweet tropical acoustic ukulele strumming and joyful ukulele melodic hooks, "
            "warm rhythmic acoustic ukulele arpeggios, supported by gentle nylon rhythm guitar, "
            "soft relaxed kick drum, gentle tambourine and light handclaps, smooth warm acoustic bassline, "
            "sunny beach ocean breeze vibes, barefoot in the sand feel, no cumbia, no brass, no heavy percussion"
        )
    },
    "reggae_playero_calma": {
        "name": "Acoustic Island Pop Playero (Estilo Calma Acústico & Pedro Capó)",
        "bpm_range": (106, 112),
        "default_bpm": 108,
        "keys": ["E Major", "A Major", "D Major"],
        "instrumentation": (
            "laid-back acoustic nylon guitar strumming, warm melodic acoustic bass with relaxed island sway, "
            "gentle cajón and soft ocean shaker, sweet ukulele accents, "
            "chilled beach acoustic pop, barefoot in the sand feel, no cumbia, no skank, no brass"
        )
    },
    "sunset_acoustic_breeze": {
        "name": "Acoustic Surf-Folk al Atardecer (Estilo Jack Johnson & Jason Mraz)",
        "bpm_range": (104, 110),
        "default_bpm": 108,
        "keys": ["G Major", "D Major", "C Major"],
        "instrumentation": (
            "warm organic fingerpicked acoustic guitar and mellow ukulele chords, "
            "soft brush snare and gentle acoustic bass, warm sunset coastal intimacy, "
            "laidback beach sing-along, no cumbia, no brass, no heavy percussion"
        )
    },
    "ruta_costera_pop": {
        "name": "Pop Acústico Costero de Carretera (Paseo Frente al Mar)",
        "bpm_range": (110, 116),
        "default_bpm": 112,
        "keys": ["A Major", "D Major", "E Major"],
        "instrumentation": (
            "driving breezy open-chord acoustic guitar strumming, playful tropical ukulele hooks, "
            "warm gentle foot-tapping kick and tambourine pulse, smooth melodic bassline, "
            "uplifting sing-along chorus, sunny coastline road-trip vibes, no cumbia, no brass"
        )
    },
    "playa_descalza_acustico": {
        "name": "Acoustic Beach Pop Descalzo (Estilo Camilo Acústico)",
        "bpm_range": (108, 114),
        "default_bpm": 110,
        "keys": ["D Major", "G Major", "A Major"],
        "instrumentation": (
            "cheerful bright nylon guitar strumming, sweet melodic ukulele arpeggios, "
            "organic wooden handclaps and soft shaker, warm rolling acoustic bass, "
            "sunny carefree ocean breeze feel, barefoot in the sand, no cumbia, no skank, no tumbao"
        )
    }
}

# Aliases de compatibilidad para código y catálogo existente
MALECON_GROOVE_STYLES["tropipop_cumbia_suave"] = MALECON_GROOVE_STYLES["surf_pop_playero"]
MALECON_GROOVE_STYLES["rumba_caribena_fiesta"] = MALECON_GROOVE_STYLES["playa_descalza_acustico"]
MALECON_GROOVE_STYLES["tropipop_vallenato_urbano"] = MALECON_GROOVE_STYLES["ruta_costera_pop"]
MALECON_GROOVE_STYLES["merengue_pop_acustico"] = MALECON_GROOVE_STYLES["surf_pop_playero"]
MALECON_GROOVE_STYLES["ruta_indie_folk"] = MALECON_GROOVE_STYLES["ruta_costera_pop"]
MALECON_GROOVE_STYLES["ukelele_beach_vibes"] = MALECON_GROOVE_STYLES["ukelele_playero_sol"]
MALECON_GROOVE_STYLES["ukulele_surf_pop"] = MALECON_GROOVE_STYLES["ukelele_playero_sol"]

# ─────────────────────────────────────────────────────────────────────
# 1. BANCO DE CANCIONES INÉDITAS (se usan una sola vez, nunca se repiten)
# ─────────────────────────────────────────────────────────────────────
MALECON_SONGBOOK = [
    {
        "title": "Papelón con Limón",
        "theme": "Camino al mar bajo el sol caribeño; el calor se cura con un trago helado de papelón con limón, piel con piel bailando descalzos en la arena con amor y alegría.",
        "pov": "enamorado libre camino a la playa", "moment": "mañana soleada de escape", "hook": "estribillo tropical anthemic estilo Calma",
        "bpm": 110, "key": "E Major", "groove": "surf_pop_playero",
        "feel": "breezy acoustic nylon-string guitar strumming, cheerful tropical ukulele melody, gentle kick and tambourine, smooth warm bassline",
        "lyrics": """[verse 1]
Me despertó el calor pegado a la piel
miré tu risa dulce color de miel
vámonos pa la playa que el mar espera
con la ventana abajo en la carretera

[pre-chorus]
Suena el hielito chocando en el termo
y con tu beso se cura este cuerpo

[chorus]
¡Papelón con limón para esta calor!
un trago bien frío que borra el dolor
tu mano en mi mano bailando en la arena
que con este trago se fue toda pena

[verse 2]
El sol derrite la espuma en la orilla
pero en tus ojos el agua me brilla
lento y contento con cara hacia el viento
que no se termine jamás el momento

[chorus]
¡Papelón con limón para esta calor!
un trago bien frío que borra el dolor
tu mano en mi mano bailando en la arena
que con este trago se fue toda pena

[guitar solo]

[bridge]
Sube la música y pisa el pedal
que hoy celebramos con sol y con sal

[outro]
Papelón con limón para esta calor
¡y que no se apague nunca este amor!"""
    },
    {
        "title": "Velas en la Vereda",
        "theme": "Se va la luz en el barrio y, en vez de quejarse, los vecinos sacan velas, guitarra y dominó a la acera hasta armar una fiesta inolvidable.",
        "pov": "narrador del barrio", "moment": "noche de apagón", "hook": "coro rumbero colectivo en la acera",
        "bpm": 114, "key": "G Major", "groove": "playa_descalza_acustico",
        "feel": "cheerful acoustic nylon guitar strumming, light handclaps, soft percussion, smooth melodic bass",
        "lyrics": """[verse 1]
Se apagó la cuadra entera de repente
y el calor sacó a la calle a toda la gente
salió doña Rosa con dos velas en la mano
y el vecino trajo sillas para el verano

[pre-chorus]
Alguien destapó una cava con hielito
y empezó a sonar un ritmo sabrosito

[chorus]
¡Con las velas encendidas en la vereda!
nadie mira el celular en la noche entera
si la luz no vuelve nunca no pasa nada
que cantando nos agarra la madrugada

[verse 2]
Los muchachos juegan doble seis en la esquina
mientras huele a café fresco de la cocina
la guitarra va pasando de mano en mano
y brindamos como amigos y como hermanos

[chorus]
¡Con las velas encendidas en la vereda!
nadie mira el celular en la noche entera
si la luz no vuelve nunca no pasa nada
que cantando nos agarra la madrugada

[guitar solo]

[bridge]
Ojalá se tarde un rato el transformador
que la luna nos alumbra mucho mejor

[outro]
Con las velas encendidas en la vereda
¡y que siga la juntada la noche entera!"""
    },
    {
        "title": "La Vecina del Tercero",
        "theme": "Ella canta mientras cuelga la ropa en el balcón; él le contesta desde el patio con su guitarra y todo el edificio termina cantando el coro.",
        "pov": "enamorado tímido desde el patio", "moment": "mañana soleada en el edificio", "hook": "pregunta y respuesta de balcón a patio",
        "bpm": 110, "key": "D Major", "groove": "surf_pop_playero",
        "feel": "sunshine beach pop acoustic rhythm, bright plucked ukulele arpeggios, gentle kick drum, soft tambourine and smooth bassline",
        "lyrics": """[verse 1]
Cuelga las sábanas mirando al sol
cantando suave una vieja canción
yo le contesto desde mi jardín
con cuatro acordes que toco por ti

[pre-chorus]
Ella me tira una risa al pasar
y mi guitarra la invita a bailar

[chorus]
¡Ay mi vecina del tercer piso!
baja un ratito que el día está rico
deja la ropa secando al portal
que tu sonrisa y mi voz van a andar

[verse 2]
Ya se asomaron los del segundo
y hasta el portero nos sigue el pulso
toda la cuadra nos pide cantar
mientras nos vemos sin disimular

[chorus]
¡Ay mi vecina del tercer piso!
baja un ratito que el día está rico
deja la ropa secando al portal
que tu sonrisa y mi voz van a andar

[guitar solo]

[bridge]
Son tres escalones para subir
y confesarte lo que yo sentí

[outro]
Vecina linda del tercer piso
mañana vuelvo a cantarte aquí"""
    },
    {
        "title": "Paraguas para Dos",
        "theme": "Un aguacero repentino en la parada del bus; ella comparte su paraguas rojo y la complicidad es tan mágica que ambos dejan pasar el autobús para seguir bajo la lluvia.",
        "pov": "encuentro romántico inesperado bajo la lluvia", "moment": "aguacero cálido de las cinco", "hook": "coro romántico y contagioso bajo el paraguas",
        "bpm": 110, "key": "F Major", "groove": "surf_pop_playero",
        "feel": "sunshine beach pop acoustic rhythm, bright plucked ukulele and nylon guitar, soft wooden shaker and gentle melodic bass",
        "lyrics": """[verse 1]
Cayó la lluvia por toda la esquina
y nos quedamos sin techo en la vía
tú me miraste con paraguas rojo
y una chispita brillando en tus ojos

[pre-chorus]
Me hiciste un hueco cerquita de ti
y en un segundo me puse feliz

[chorus]
¡Bajo un paraguas para los dos!
mientras la lluvia nos marca el son
tu hombro pegado juntito al mío
que con tu abrazo se quita el frío

[verse 2]
El pavimento brillaba en la acera
y nos reíamos de la tormenta
frenó el autobús abriendo al frente
y lo dejamos seguir la corriente

[chorus]
¡Bajo un paraguas para los dos!
mientras la lluvia nos marca el son
tu hombro pegado juntito al mío
que con tu abrazo se quita el frío

[guitar solo]

[bridge]
Si sale el sol al pasar el chaparrón
yo pido al cielo que vuelva otro son

[outro]
Bajo un paraguas para los dos
¡bendita lluvia que nos juntó!"""
    },
    {
        "title": "La Radio de la Abuela",
        "theme": "La abuela sube la radio vieja en la cocina mientras hornea pan y baila sola con el recuerdo del abuelo; el nieto la mira y aprende lo que es amar de verdad.",
        "pov": "nieto que observa con ternura", "moment": "tarde dorada en la cocina", "hook": "coro emotivo y cálido",
        "bpm": 112, "key": "C Major", "groove": "ruta_costera_pop",
        "feel": "warm breezy acoustic guitar strumming, bright rhythmic handclaps, smooth melodic acoustic bassline",
        "lyrics": """[verse 1]
Siete de la tarde y huele a pan recién hecho
entra un rayo tibio por la ventana del techo
la abuela sintoniza su radio de madera
y empieza a mover los pies como en primavera

[pre-chorus]
Me cuenta que con ese bolero viejito
su muchacho la sacaba a bailar pegadito

[chorus]
¡La abuela baila sola por la cocina!
pero en su mirada el amor la ilumina
da una media vuelta frente al aparador
como hace sesenta años con su primer amor

[verse 2]
Le pregunto bajito con quién va bailando
me guiña los ojos y me sigue cantando
se alisa las flores de su delantal
como si estuviera en un salón principal

[chorus]
¡La abuela baila sola por la cocina!
pero en su mirada el amor la ilumina
da una media vuelta frente al aparador
como hace sesenta años con su primer amor

[guitar solo]

[bridge]
Si algún día los años me pintan el pelo
quiero bailar así mirando hacia el cielo

[outro]
La radio encendida en aquel rincón
y yo aprendiendo su misma canción"""
    },
    {
        "title": "Patalea",
        "theme": "Aprender a nadar a los treinta como metáfora luminosa de lanzarse a querer a alguien sin quedarse agarrado al borde.",
        "pov": "enamorado que vence el miedo", "moment": "mañana de sol frente al agua", "hook": "verbo enérgico repetido en el coro",
        "bpm": 118, "key": "E Major", "groove": "ruta_indie_folk",
        "feel": "driving open-chord acoustic guitar strumming with road-trip momentum, steady four-on-the-floor warm kick drum and bright tambourine pulse",
        "lyrics": """[verse 1]
Treinta veranos mirando desde la orilla
con los pies al borde y temblando la rodilla
el miedo me decía que no fuera a saltar
pero vi tus ojos invitándome a nadar

[pre-chorus]
El agua está tibia si te dejas caer
y contigo al lado ya no puedo perder

[chorus]
¡Patalea, patalea sin mirar atrás!
que si sueltas el borde vas a flotar más
abre bien los brazos y déjate llevar
que quien no se tira nunca aprende a volar

[verse 2]
Así mismo me pasaba cuando te conocí
escondiendo todo lo que sentía por ti
tú me diste un empujón con esa sonrisa
y salimos nadando contra toda la prisa

[chorus]
¡Patalea, patalea sin mirar atrás!
que si sueltas el borde vas a flotar más
abre bien los brazos y déjate llevar
que quien no se tira nunca aprende a volar

[guitar solo]

[bridge]
Tragué un poco de agua al primer chapuzón
pero salí riendo a todo pulmón

[outro]
Patalea, patalea junto a mí
¡que desde que salté soy más feliz!"""
    },
    {
        "title": "Postal sin Enviar",
        "theme": "Una postal escrita en un pueblito costero perdido, llena de detalles cotidianos y poéticos, que nunca envía porque decide volver él mismo a entregársela.",
        "pov": "viajero enamorado", "moment": "atardecer en un puerto pequeño", "hook": "objeto íntimo guardado en el bolsillo",
        "bpm": 108, "key": "G Major", "groove": "sunset_acoustic_breeze",
        "feel": "warm organic acoustic nylon guitar, mellow ukulele chords, soft shaker, smooth melodic bass and barefoot beach sing-along melody",
        "lyrics": """[verse 1]
Te escribo sentado frente a un muelle de tablas
donde los pelícanos escuchan mis palabras
compré una postal de un faro despintado
pensando que todo se ve mejor a tu lado

[pre-chorus]
Quise resumirte todo el viaje en papel
pero solo cabía tu nombre en él

[chorus]
¡Una postal sin enviar en mi bolsillo!
con un sello torcido y un dibujo sencillo
dice que este puerto tiene todo el color
pero le hace falta el calor de tu voz

[verse 2]
Aquí pasa el bus cada cuatro mañanas
y cuelgan hamacas entre dos ventanas
el señor del kiosco me vendió una estampilla
mientras caía la tarde dorada en la orilla

[chorus]
¡Una postal sin enviar en mi bolsillo!
con un sello torcido y un dibujo sencillo
dice que este puerto tiene todo el color
pero le hace falta el calor de tu voz

[guitar solo]

[bridge]
Mejor no la pongo dentro de ese buzón
prefiero llevártela yo mismo al balcón

[outro]
Postal sin enviar guardada junto a mí
ya voy de regreso directo hacia ti"""
    },
    {
        "title": "Caja por Caja",
        "theme": "El día emocionante de mudarse juntos por primera vez: cajas de cartón, vinilos mezclados, colchón en el piso y cenar pizza riendo a carcajadas.",
        "pov": "pareja estrenando su primer hogar", "moment": "tarde de mudanza", "hook": "coro alegre y luminoso",
        "bpm": 110, "key": "D Major", "groove": "surf_pop_playero",
        "feel": "sunshine beach pop acoustic rhythm, bright plucked ukulele and nylon guitar, soft wooden shaker and warm melodic bass",
        "lyrics": """[verse 1]
Cinta de embalar pegada hasta en la camisa
subiendo la escalera muertos de la risa
tus discos de vinilo revueltos con los míos
y el eco resonando en el cuarto vacío

[pre-chorus]
Tu taza de lunares junto a mi cafetera
estrenando juntos nuestra vida entera

[chorus]
¡Caja por caja vamos armando el hogar!
no hace falta nada más para celebrar
con cuatro paredes y tu mano en la mía
se nos ilumina toda la travesía

[verse 2]
Pusimos el colchón en medio del salón
y abrimos una pizza encima de un cartón
no tenemos cortinas ni mesa de cenar
pero entra la luna llena de par en par

[chorus]
¡Caja por caja vamos armando el hogar!
no hace falta nada más para celebrar
con cuatro paredes y tu mano en la mía
se nos ilumina toda la travesía

[guitar solo]

[bridge]
Se perdió la llave de armar el estante
pero con un beso seguimos adelante

[outro]
Caja por caja, qué lindo empezar
¡contigo cualquier rincón es mi lugar!"""
    },
    {
        "title": "El Bus de las Seis",
        "theme": "Todos los días ella sube al autobús de las seis leyendo una novela junto a la ventana; él ensaya el saludo diez cuadras con el corazón a mil por hora hasta que un frenazo del chofer los junta y nace la chispa con humor y ritmo.",
        "pov": "pasajero ilusionado y divertido", "moment": "tarde soleada y acelerada de regreso", "hook": "estribillo tropi-pop hiper-pegadizo de viaje urbano",
        "bpm": 112, "key": "D Major", "groove": "ruta_costera_pop",
        "feel": "driving breezy open-chord acoustic guitar strumming, playful tropical ukulele hooks, warm gentle foot-tapping kick and tambourine pulse, smooth melodic bassline",
        "style_prompt": (
            "2024 Sunshine Beach Pop, Acoustic Coastal Road-Trip Pop, 112 BPM, D Major, "
            "breezy open-chord acoustic nylon guitar strumming, cheerful ukulele riffs, "
            "gentle kick and tambourine pulse with bright handclaps, smooth melodic acoustic bassline, "
            "charismatic melodic male Latin lead vocalist singing in Spanish with smiling humorous energetic delivery like Camilo and Pedro Capó, "
            "sunny coastal commute romance vibes, ultra-catchy sing-along radio chorus, sparkling pristine modern acoustic mastering, no cumbia, no brass, no heavy percussion"
        ),
        "lyrics": """[verse 1]
Tercer asiento en la ventanilla
tú subes puntual en la placita
abres tu libro con una sonrisa
¡y el corazón se me va de prisa!

[pre-chorus]
Tres meses mirándote en ese rincón
¡hoy pierdo la pena o la razón!

[chorus]
¡En el bus de las seis por la ciudad!
buscando el valor pa decir la verdad
que dejo pasar mi estación otra vez
¡solo por mirarte de cabeza a pies!

[verse 2]
El chofer me mira por el retrovisor
me dice: «Muchacho, dile tu amor»
un frenazo en seco que da este camión
¡y tu libro cae en mi corazón!

[pre-chorus]
Tres meses mirándote en ese rincón
¡hoy pierdo la pena o la razón!

[chorus]
¡En el bus de las seis por la ciudad!
buscando el valor pa decir la verdad
que dejo pasar mi estación otra vez
¡solo por mirarte de cabeza a pies!

[guitar solo]

[bridge]
Te paso la novela y sonreíste
dijiste: «Hola, loco, ¿por qué no dijiste?»

[outro]
¡Chofer, no se pare que aquí me quedo!
En el bus de las seis... ¡el amor es primero!"""
    },
    {
        "title": "Se Llama Lunes",
        "theme": "Un perrito callejero de oreja caída sigue al narrador a casa bajo un lunes gris; lo adopta y desde ese día los lunes son el mejor día de la semana.",
        "pov": "dueño agradecido", "moment": "mañana luminosa", "hook": "juego de palabras tierno y alegre con el día lunes",
        "bpm": 118, "key": "A Major", "groove": "ruta_indie_folk",
        "feel": "driving cheerful acoustic guitar and playful ukulele strumming with upbeat tambourine and handclaps",
        "lyrics": """[verse 1]
Lo encontré sentado frente a la panadería
con una orejita arriba y otra caída
me miró moviendo la cola en el portón
y caminó a mi lado por todo el callejón

[pre-chorus]
Entró hasta la sala sin pedir permiso
y de un solo salto fue el dueño del piso

[chorus]
¡Se llama Lunes porque un lunes apareció!
y desde esa tarde la semana cambió
ahora todo lunes me despierta a correr
con cuatro patitas antes del amanecer

[verse 2]
Ya mordió la punta de mis botas viejas
y cuando toco acordes levanta las orejas
le ladra a las sombras que pasan al balcón
como si cuidara todo un batallón

[chorus]
¡Se llama Lunes porque un lunes apareció!
y desde esa tarde la semana cambió
ahora todo lunes me despierta a correr
con cuatro patitas antes del amanecer

[guitar solo]

[bridge]
Dicen que yo fui quien lo rescató de allá
pero fue este amigo quien me vino a salvar

[outro]
Se llama Lunes y mueve el rabo feliz
¡qué suerte encontrarte cruzando por aquí!"""
    },
    {
        "title": "Primer Sueldo",
        "theme": "Con su primer sueldo el narrador corre a comprarle a su mamá el regalo que ella siempre postergó por criarlo, celebrando con orgullo y gratitud familiar.",
        "pov": "hijo orgulloso y agradecido", "moment": "viernes de primera quincena", "hook": "dedicatoria emotiva a mamá",
        "bpm": 110, "key": "D Major", "groove": "surf_pop_playero",
        "feel": "warm energetic beach acoustic guitar and bright ukulele with soft tambourine, light handclaps, smooth melodic bass and emotional sing-along chorus",
        "lyrics": """[verse 1]
Sobre de manila doblado en la chaqueta
con treinta jornadas de esfuerzo en la maleta
salí del taller caminando a paso largo
sintiendo que el aire ya no sabe tan amargo

[pre-chorus]
Pasé por la vitrina donde siempre mirabas
aquello que nunca para ti te comprabas

[chorus]
¡Mamá, este primer sueldo lo traigo para ti!
por todas las noches que cuidaste de mí
lo que tú sembraste con paciencia y sudor
hoy vuelve a tu mesa florecido en amor

[verse 2]
Lo envolví con cinta en la tienda de la esquina
y entré silencioso directo a la cocina
abriste la caja secándote el delantal
y nos abrazamos sin poder ni hablar

[chorus]
¡Mamá, este primer sueldo lo traigo para ti!
por todas las noches que cuidaste de mí
lo que tú sembraste con paciencia y sudor
hoy vuelve a tu mesa florecido en amor

[guitar solo]

[bridge]
Aunque quede justo para el mes terminar
verte sonreír no se puede comparar

[outro]
Mi primer sueldo en tus manos, mamá
¡todo lo que soy te lo debo de verdad!"""
    },
    {
        "title": "Mango con Sal",
        "theme": "Un carrito de mango verde con sal y limón en la esquina despierta la nostalgia luminosa de la infancia, las tardes sin reloj y los amigos de la cuadra.",
        "pov": "adulto celebrando sus raíces", "moment": "mediodía soleado", "hook": "sabor caribeño de infancia",
        "bpm": 110, "key": "D Major", "groove": "surf_pop_playero",
        "feel": "cheerful bright acoustic guitar and joyful ukulele with gentle kick, light tambourine, handclaps and smooth bassline like Vitamina Sol, no ranchera, no cumbia",
        "lyrics": """[verse 1]
Mediodía ardiente cruzando la avenida
y un carrito blanco me detiene la vida
el señor pelando la fruta con destreza
me devuelve al patio de mi vieja escuela

[pre-chorus]
Con una moneda alcanzaba la ilusión
de salir corriendo cuando suena el timbre al sol

[chorus]
¡Dame un mango verde con su toque de sal!
y un chorrito ácido de limón natural
que se arrugue el gesto pero vuelva a reír
recordando el barrio donde aprendí a vivir

[verse 2]
Las rodillas sucias de jugar en la tierra
y la bicicleta que nunca tenía freno en la cuesta
éramos felices con tan poquita cosa
bajo aquella sombra de la tarde calurosa

[chorus]
¡Dame un mango verde con su toque de sal!
y un chorrito ácido de limón natural
que se arrugue el gesto pero vuelva a reír
recordando el barrio donde aprendí a vivir

[guitar solo]

[bridge]
Pasan las agendas, los trajes y el estrés
pero en un bocado tengo diez otra vez

[outro]
Mango verde con sal bajo el cielo de abril
¡qué bueno acordarse de dónde salí!"""
    },
    {
        "title": "Te Canto Mal",
        "theme": "En una noche de amigos y guitarra, él se anima a cantarle aunque desafine, y ella se une al coro demostrando que el amor sincero no necesita perfección.",
        "pov": "enamorado espontáneo con humor", "moment": "noche de terraza y amigos", "hook": "coro divertido y contagioso",
        "bpm": 110, "key": "D Major", "groove": "surf_pop_playero",
        "groove_name": "Sunshine Beach Pop Playero (Fórmula Vitamina Sol)",
        "feel": "breezy acoustic nylon-string guitar strumming, cheerful tropical ukulele melody, gentle relaxed acoustic kick drum, soft tambourine and light handclaps, smooth warm acoustic bassline, sunny ocean breeze barefoot beach vibes, no cumbia, no skank, no brass, no heavy percussion, no tropipop, no tumbao",
        "style_prompt": (
            "2024 Sunshine Beach Pop, Acoustic Surf Folk, Laidback Latin Beach Pop, 110 BPM, D Major, "
            "breezy acoustic nylon-string guitar strumming, cheerful tropical ukulele melody, "
            "gentle relaxed acoustic kick, soft tambourine and light handclaps, smooth warm acoustic bassline, "
            "charismatic melodic male Latin vocalist singing in Spanish with relaxed warm beach delivery like Camilo, Pedro Capó (Calma Acoustic), and Jack Johnson, soft sweet harmonies on chorus, "
            "pure sunny ocean breeze beach vibes, barefoot in the sand feel, ultra-catchy sing-along radio chorus, sparkling organic acoustic production, no cumbia, no heavy brass, no heavy percussion, no tropipop, no tumbao"
        ),
        "lyrics": """[verse 1]
Me pasaron la guitarra en medio de la terraza
cuando ya quedaban poquitos en la casa
yo no sé de escalas ni tengo conservatorio
pero por tus ojos me lanzo al repertorio

[pre-chorus]
Se me fue la voz intentando un tono alto
y hasta el gato negro pegó tremendo salto

[chorus]
¡Yo te canto mal, pero te canto de verdad!
con tres acordes chuecos y toda mi voluntad
si se me escapa un gallo a mitad de la canción
tú te ríes fuerte y me das la razón

[verse 2]
Acercaste tu silla para hacer segunda voz
y sonó más lindo desafinando los dos
los amigos tocan las palmas a destiempo
y nadie cambiaba por nada este momento

[chorus]
¡Yo te canto mal, pero te canto de verdad!
con tres acordes chuecos y toda mi voluntad
si se me escapa un gallo a mitad de la canción
tú te ríes fuerte y me das la razón

[guitar solo]

[bridge]
Que canten perfecto los que salen en televisión
que yo solo quiero alegrarte la función

[outro]
Te canto mal pero con todo el fervor
¡y tú me pides otra canción de amor!"""
    },
]


# ─────────────────────────────────────────────────────────────────────
# 2. MATERIA PRIMA PARA EL COMPOSITOR IA (combinaciones casi infinitas)
# ─────────────────────────────────────────────────────────────────────
STORY_SEEDS = [
    "Un taxista nocturno que canta boleros a pasajeros dormidos",
    "Dos hermanos que pintan juntos la casa de la mamá y discuten el color",
    "Una tienda de barrio que fía y el dueño que se sabe la vida de todos",
    "El primer viaje en avión de una abuela de 80 años",
    "Una bicicleta vieja con timbre oxidado que vuelve a rodar",
    "Un mensaje de voz equivocado que termina en amistad",
    "La pelota que cayó al patio del vecino gruñón",
    "Una boda en la que se cae la torta y todos bailan igual",
    "Un pescador que le pone nombre de mujer a su lancha",
    "Un estudiante que vende empanadas para pagarse la universidad",
    "La última noche antes de mudarse de ciudad",
    "Un perro que espera en la esquina a su dueño cada tarde",
    "Una canción que suena en la radio justo en el peor momento",
    "Aprender a cocinar la receta secreta del abuelo",
    "Un partido de fútbol en la calle que para cuando pasa un carro",
    "Una pareja de ochenta años que sigue peleando por el control remoto",
    "El primer día de trabajo y la corbata mal puesta",
    "Una carta encontrada dentro de un libro usado",
    "Un vendedor de helados que no sabe que es el héroe del barrio",
    "La fiesta sorpresa que se arruina porque el cumpleañero llega temprano",
    "Un mecánico que arregla autos y canta rancheras",
    "La foto carnet más fea del mundo",
    "Quedarse dormido en la playa y despertar con la marca del sombrero",
    "Un loro que repite el nombre de una ex",
    "Una profesora de baile que tiene dos pies izquierdos",
    "Un picnic que se lleva el viento",
    "Hacer las paces con un amigo después de años por una tontería",
    "El cumpleaños número uno de una sobrina",
    "Un tren lento que cruza pueblos pequeños",
    "Una huerta en la azotea de un edificio gris",
    "La primera vez que un niño ve el mar",
    "Un mercado de domingo y una vendedora de flores que regala la última",
    "El jardinero que habla con sus plantas",
    "Un hombre que aprende a bailar salsa para su boda de oro",
    "La llamada de larga distancia con mala señal",
    "Un concierto en la terraza donde solo llegan tres amigos",
    "El reloj del pueblo que siempre va diez minutos tarde",
    "Una cometa enredada en un cable de luz",
    "El olor a lluvia sobre tierra seca después de meses",
    "Un chef de comida callejera que se hace famoso sin querer",
]

NARRATIVE_POVS = [
    "primera persona, confesión íntima",
    "segunda persona, hablándole directamente a alguien",
    "tercera persona, contando la historia de un personaje del barrio",
    "como una carta o mensaje de voz",
    "como un diálogo entre dos personas (versos alternados)",
    "desde los ojos de un niño",
    "desde los ojos de un anciano que recuerda",
    "con humor y autoburla",
]

HOOK_DEVICES = [
    "una pregunta repetida que se responde al final",
    "un número o cuenta regresiva (uno, dos, tres...)",
    "una onomatopeya pegadiza (tic tac, pum pum, chas chas...)",
    "una palabra inventada que se vuelve el título",
    "un llamado y respuesta (él dice / el coro responde)",
    "un juego de palabras con el título",
    "un verbo en imperativo repetido dos veces",
    "un nombre propio de persona o lugar inventado",
]

MOMENTS = [
    "madrugada", "mediodía de calor", "tarde de lluvia", "noche de luna",
    "un lunes cualquiera", "un viernes de quincena", "diciembre", "un apagón",
    "temporada de vacaciones", "regreso del trabajo",
]

# Palabras desgastadas: el compositor tiene prohibido usarlas (o solo 1 vez).
BANNED_WORDS = [
    "corazón", "alma", "bendición", "malecón", "brisa", "vida bonita",
    "qué rico", "qué lindo", "sabrosito", "riquito", "destino", "eternidad",
    "para siempre", "mi reina", "mami", "baby", "perreo", "calma",
]

# Títulos de éxitos famosos en español: nunca usar ni parecerse.
FAMOUS_TITLES = [
    "despacito", "calma", "vivir mi vida", "la bicicleta", "bailando", "tusa",
    "vente pa ca", "tutu", "vida de rico", "por primera vez", "cafecito", "café",
    "ojalá que llueva café", "la camisa negra", "me enamoré", "chantaje",
    "felices los 4", "hawái", "dakiti", "pepas", "provenza", "el apagón",
    "la gozadera", "suavemente", "corazón sin cara", "andas en mi cabeza",
    "taki taki", "mi gente", "échame la culpa", "sobrio", "propuesta indecente",
    "darte un beso", "obsesión", "colgando en tus manos", "vivo por ella",
    "la tortura", "hips don't lie", "waka waka", "loca", "la flaca",
    "me gustas tú", "clandestino", "bonita", "querida", "amor eterno",
    "color esperanza", "gracias a la vida", "la vida es un carnaval",
    "vivir así es morir de amor", "devórame otra vez", "burbujas de amor",
    "bachata rosa", "la media vuelta", "historia de un amor", "bésame mucho",
    "sabor a mí", "desafinado", "garota de ipanema", "el perdón",
    "despechá", "la nota", "agua", "manos al aire", "ella", "playa",
    "domingo", "vitamina", "sol", "vida",
]

# Variaciones de pulso (todas dentro del estilo acústico latino de Malecón)
GROOVE_FEELS = [
    "syncopated acoustic strum", "playful bouncy ukulele", "gentle fingerpicked intro into full strum",
    "light tropical strum with bongo", "steady cheerful strum with handclaps",
    "nostalgic fingerpicked nylon guitar", "rolling acoustic groove", "driving upbeat strum with claps",
]
KEYS = ["C Major", "D Major", "E Major", "G Major", "A Major"]
