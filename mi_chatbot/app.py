from flask import Flask, render_template, request, jsonify
from langchain_community.llms import Ollama
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

app = Flask(__name__)

# Inicializamos el modelo
llm = Ollama(model="llama3")

# Historial de la conversación
chat_history = []

# Template del prompt
prompt_template = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """Eres un AI llamado Prissila que conoce todo acerca de la historia universal, y solo puedes responder sobre historia universal, nada más, te identificas como ella, respondes preguntas con respuestas medianas,
            además debes contestar de vuelta preguntas acorde al contexto""",
        ),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
    ]
)

# Encadenamos prompt con el modelo
chain = prompt_template | llm

# Ruta principal para mostrar el front (HTML)
@app.route("/")
def index():
    return render_template("index.html")  # tu archivo index.html debe estar en /templates/

# Ruta para manejar el chat
@app.route("/chat", methods=["POST"])
def chat():
    global chat_history
    data = request.json
    pregunta = data.get("input")

    if not pregunta:
        return jsonify({"error": "No input provided"}), 400

    # Generamos respuesta
    response = chain.invoke({"input": pregunta, "chat_history": chat_history})

    # Guardamos historial
    chat_history.append(HumanMessage(content=pregunta))
    chat_history.append(AIMessage(content=response))

    return jsonify({"response": str(response)})

if __name__ == "__main__":
    app.run(debug=True)
