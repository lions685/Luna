
import threading
import requests

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.utils import get_color_from_hex

# -------------------------
# CONFIGURACIÓN DE LUNA
# -------------------------

API_KEY = ""
MODEL = "gpt-6-luna"
API_URL = "https://api.openai.com/v1/responses"

INSTRUCCIONES = """
Tu nombre es Luna.
Eres una asistente virtual inteligente, amable,
cercana, simpática, natural y divertida.
Hablas español.
Ayudas con preguntas, ideas, explicaciones y conversaciones.
Mantienes el contexto de la conversación.
Tu nombre siempre es Luna.
"""

Window.clearcolor = get_color_from_hex("#10111A")


class LunaApp(App):

    def build(self):
        self.title = "Luna"
        self.historial = []
        self.esperando = False

        principal = BoxLayout(
            orientation="vertical",
            padding=10,
            spacing=8
        )

        titulo = Label(
            text="🌙 Luna",
            font_size=28,
            bold=True,
            size_hint_y=None,
            height=55,
            color=get_color_from_hex("#D5C5FF")
        )
        principal.add_widget(titulo)

        self.scroll = ScrollView()

        self.chat = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=10,
            padding=5
        )
        self.chat.bind(
            minimum_height=self.chat.setter("height")
        )

        self.scroll.add_widget(self.chat)
        principal.add_widget(self.scroll)

        barra = BoxLayout(
            size_hint_y=None,
            height=55,
            spacing=6
        )

        self.entrada = TextInput(
            hint_text="Escribe a Luna...",
            multiline=False,
            font_size=17,
            background_color=get_color_from_hex("#292B3A"),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.7, 0.7, 0.75, 1),
            cursor_color=(1, 1, 1, 1)
        )
        self.entrada.bind(
            on_text_validate=self.enviar
        )

        boton = Button(
            text="Enviar",
            size_hint_x=None,
            width=90,
            background_color=get_color_from_hex("#526FC4")
        )
        boton.bind(on_press=self.enviar)

        barra.add_widget(self.entrada)
        barra.add_widget(boton)

        principal.add_widget(barra)

        self.agregar_mensaje(
            "¡Hola! Soy Luna 🌙. ¿En qué puedo ayudarte?",
            "Luna"
        )

        return principal

    def agregar_mensaje(self, texto, quien):

        color = (
            "#365CA8" if quien == "Tú"
            else "#292B3A"
        )

        contenedor = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            padding=10
        )

        etiqueta = Label(
            text=f"{quien}: {texto}",
            color=(1, 1, 1, 1),
            halign="left",
            valign="top",
            size_hint_y=None
        )

        etiqueta.bind(
            width=lambda obj, w:
            setattr(obj, "text_size", (w, None))
        )

        etiqueta.bind(
            texture_size=lambda obj, size:
            setattr(obj, "height", size[1] + 10)
        )

        contenedor.add_widget(etiqueta)
        contenedor.height = etiqueta.height + 20
        contenedor.background_color = color

        self.chat.add_widget(contenedor)

        Clock.schedule_once(
            lambda dt: setattr(self.scroll, "scroll_y", 0),
            0.2
        )

    def enviar(self, *args):

        if self.esperando:
            return

        texto = self.entrada.text.strip()

        if not texto:
            return

        if API_KEY == "PON_AQUI_TU_API_KEY":
            self.agregar_mensaje(
                "Configura primero tu API Key en el código.",
                "Luna"
            )
            return

        self.entrada.text = ""
        self.esperando = True

        self.agregar_mensaje(texto, "Tú")

        self.historial.append({
            "role": "user",
            "content": texto
        })

        self.agregar_mensaje(
            "Estoy pensando... 🌙",
            "Luna"
        )

        hilo = threading.Thread(
            target=self.consultar_openai,
            daemon=True
        )
        hilo.start()

    def consultar_openai(self):

        try:
            respuesta = requests.post(
                API_URL,
                headers={
                    "Authorization": f"Bearer {API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": MODEL,
                    "instructions": INSTRUCCIONES,
                    "input": self.historial
                },
                timeout=120
            )

            datos = respuesta.json()

            if respuesta.status_code != 200:
                error = datos.get(
                    "error", {}
                ).get(
                    "message",
                    f"Error HTTP {respuesta.status_code}"
                )

                if self.historial and self.historial[-1]["role"] == "user":
                    self.historial.pop()

                Clock.schedule_once(
                    lambda dt, msg=error:
                    self.mostrar_error(msg)
                )
                return

            texto = datos.get("output_text", "")

            if not texto:
                for elemento in datos.get("output", []):
                    if elemento.get("type") == "message":
                        for contenido in elemento.get("content", []):
                            if contenido.get("type") == "output_text":
                                texto += contenido.get("text", "")

            if not texto:
                texto = "No recibí una respuesta de texto."

            self.historial.append({
                "role": "assistant",
                "content": texto
            })

            Clock.schedule_once(
                lambda dt, msg=texto:
                self.mostrar_respuesta(msg)
            )

        except Exception as error:
            mensaje = str(error)

            if self.historial and self.historial[-1]["role"] == "user":
                self.historial.pop()

            Clock.schedule_once(
                lambda dt, msg=mensaje:
                self.mostrar_error(msg)
            )

    def mostrar_respuesta(self, texto):
        self.esperando = False
        self.agregar_mensaje(texto, "Luna")

    def mostrar_error(self, texto):
        self.esperando = False
        self.agregar_mensaje(
            "Error: " + texto,
            "Luna"
        )


if __name__ == "__main__":
    LunaApp().run()
