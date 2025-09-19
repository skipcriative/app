// Mock data for corporate responses based on the PDF content
export const getMockResponse = () => {
  return [
    {
      type: "Esclarecimento",
      description: "Foca em esclarecer pontos para evitar mal-entendidos",
      text: "Entendo sua colocação, mas acredito que seja importante esclarecermos esse ponto para evitar mal-entendidos."
    },
    {
      type: "Alinhamento",
      description: "Busca alinhar expectativas para uma resolução justa",
      text: "Concordo parcialmente, mas gostaria de alinhar expectativas para que possamos avançar de forma justa e respeitosa."
    }
  ];
};

// Common workplace situations for reference
export const commonSituations = [
  "Um colega me interrompeu durante uma apresentação importante",
  "Meu chefe me deu uma tarefa urgente sem contexto suficiente",
  "Um cliente enviou um email agressivo reclamando de um atraso",
  "Um colega está tentando jogar a responsabilidade dele para mim",
  "O parceiro do projeto perdeu o prazo e está atrasando tudo",
  "Recebi um feedback muito duro e sem justificativa clara",
  "Um colega fez um comentário desrespeitoso na reunião",
  "Estou sempre sendo chamado para fazer coisas fora da minha função",
  "Me pediram para fazer hora extra sem motivo válido",
  "Descobri que estão espalhando informações incorretas usando meu nome"
];