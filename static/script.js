async function enviarMensagem(){

    let input = document.getElementById("mensagem")

    let mensagem = input.value

    if(mensagem == "") return

    let chat = document.getElementById("chat")

    chat.innerHTML += `
        <p><strong>Você:</strong> ${mensagem}</p>
    `

    input.value = ""

    let resposta = await fetch("/perguntar", {

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body: JSON.stringify({
            mensagem: mensagem
        })
    })

    let dados = await resposta.json()

    chat.innerHTML += `
        <p><strong>Jarvis:</strong> ${dados.resposta}</p>
    `

    chat.scrollTop = chat.scrollHeight
}