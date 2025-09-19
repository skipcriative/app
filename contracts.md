# API Contracts - Poliglota das Corporações

## Frontend-Backend Integration Protocol

### Current Mock Data Structure
```javascript
// mockData.js - será substituído por dados reais da API
responses: [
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
]
```

### API Endpoints to Implement

#### 1. POST /api/situations/generate
**Request:**
```json
{
  "situation": "string (descrição da situação)",
  "user_id": "string (opcional - para histórico)"
}
```

**Response:**
```json
{
  "situation_id": "string",
  "responses": [
    {
      "type": "string",
      "description": "string", 
      "text": "string",
      "category": "standard|ai_enhanced"
    }
  ],
  "created_at": "timestamp"
}
```

#### 2. GET /api/situations/history
**Query Params:** `user_id` (opcional)
**Response:**
```json
{
  "history": [
    {
      "situation_id": "string",
      "situation": "string",
      "responses": [...],
      "created_at": "timestamp"
    }
  ]
}
```

### Backend Implementation Plan

#### 1. Database Models
- **Situation**: id, text, user_id, created_at
- **Response**: id, situation_id, type, description, text, category

#### 2. Business Logic
- **Standard Responses**: Usar as 2 respostas do PDF como base
- **AI Enhanced Responses**: Usar Emergent LLM para gerar respostas personalizadas
- **Response Categories**: 
  - Diplomatic/Standard (do PDF)
  - Personalized (gerada por IA)
  - Assertive (nova categoria)

#### 3. Integration Points
- **Emergent LLM**: Para gerar respostas contextualizadas
- **MongoDB**: Para armazenar histórico

### Frontend Changes Required

#### 1. Replace Mock Data
- Remover `getMockResponse()` do mockData.js
- Implementar chamadas para `/api/situations/generate`
- Adicionar loading states mais detalhados

#### 2. Add New Features
- Botão para ver histórico
- Opção de gerar mais tipos de resposta
- Indicador de categoria da resposta (padrão vs IA)

#### 3. Error Handling
- Tratar erros de API
- Fallback para respostas padrão se IA falhar
- Melhor feedback para usuário

### Integration Steps
1. Implementar modelos MongoDB
2. Criar endpoints da API
3. Integrar Emergent LLM
4. Atualizar frontend para usar API real
5. Implementar funcionalidades de histórico
6. Testar integração completa