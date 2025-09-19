import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Textarea } from './ui/textarea';
import { Badge } from './ui/badge';
import { Copy, MessageSquare, Briefcase, Users, CheckCircle } from 'lucide-react';
import { useToast } from '../hooks/use-toast';
import { getMockResponse } from '../utils/mockData';

const CorporateTranslator = () => {
  const [situation, setSituation] = useState('');
  const [responses, setResponses] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [copiedIndex, setCopiedIndex] = useState(null);
  const { toast } = useToast();

  const handleGenerate = async () => {
    if (!situation.trim()) {
      toast({
        title: "Campo obrigatório",
        description: "Por favor, descreva a situação que você está enfrentando.",
        variant: "destructive"
      });
      return;
    }

    setIsLoading(true);
    
    // Simulate API call with mock data
    setTimeout(() => {
      const mockResponses = getMockResponse();
      setResponses(mockResponses);
      setIsLoading(false);
      toast({
        title: "Respostas geradas!",
        description: "Suas opções corporativas estão prontas para uso.",
      });
    }, 1500);
  };

  const copyToClipboard = async (text, index) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedIndex(index);
      toast({
        title: "Copiado!",
        description: "Resposta copiada para a área de transferência.",
      });
      setTimeout(() => setCopiedIndex(null), 2000);
    } catch (err) {
      toast({
        title: "Erro",
        description: "Falha ao copiar. Tente novamente.",
        variant: "destructive"
      });
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-gray-100">
      {/* Header */}
      <div className="bg-white border-b shadow-sm">
        <div className="max-w-4xl mx-auto px-6 py-8">
          <div className="text-center">
            <div className="flex items-center justify-center mb-4">
              <div className="bg-slate-900 p-3 rounded-lg mr-3">
                <MessageSquare className="h-8 w-8 text-white" />
              </div>
              <h1 className="text-4xl font-bold text-slate-900">
                Poliglota das Corporações
              </h1>
            </div>
            <p className="text-lg text-slate-600 max-w-2xl mx-auto">
              Transforme situações do dia a dia em respostas corporativas diplomáticas e profissionais
            </p>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-4xl mx-auto px-6 py-12">
        {/* Input Section */}
        <Card className="mb-8 shadow-lg border-0">
          <CardHeader className="bg-slate-900 text-white rounded-t-lg">
            <CardTitle className="flex items-center">
              <Briefcase className="mr-2 h-5 w-5" />
              Descreva sua situação
            </CardTitle>
            <CardDescription className="text-slate-300">
              Conte-nos o que aconteceu no trabalho e nós geraremos respostas corporativas apropriadas
            </CardDescription>
          </CardHeader>
          <CardContent className="p-6">
            <Textarea
              placeholder="Ex: Um colega me interrompeu durante uma apresentação importante..."
              value={situation}
              onChange={(e) => setSituation(e.target.value)}
              className="min-h-32 text-base border-slate-300 focus:border-slate-500"
            />
            <div className="flex justify-between items-center mt-4">
              <div className="text-sm text-slate-500">
                {situation.length}/500 caracteres
              </div>
              <Button 
                onClick={handleGenerate}
                disabled={isLoading}
                className="bg-slate-900 hover:bg-slate-800 transition-colors duration-200 px-8"
              >
                {isLoading ? 'Gerando...' : 'Gerar Respostas'}
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Results Section */}
        {responses.length > 0 && (
          <div className="space-y-6">
            <div className="text-center mb-8">
              <h2 className="text-2xl font-semibold text-slate-900 mb-2">
                Suas Opções Corporativas
              </h2>
              <p className="text-slate-600">
                Escolha a resposta que melhor se adequa ao seu contexto
              </p>
            </div>

            {responses.map((response, index) => (
              <Card key={index} className="shadow-lg border-0 hover:shadow-xl transition-shadow duration-300">
                <CardHeader className="bg-gradient-to-r from-slate-50 to-gray-50 border-b">
                  <CardTitle className="flex items-center justify-between">
                    <div className="flex items-center">
                      <Users className="mr-2 h-5 w-5 text-slate-700" />
                      <span className="text-slate-900">Opção {index + 1}</span>
                    </div>
                    <Badge variant="secondary" className="bg-slate-100 text-slate-700">
                      {response.type}
                    </Badge>
                  </CardTitle>
                  <CardDescription className="text-slate-600">
                    {response.description}
                  </CardDescription>
                </CardHeader>
                <CardContent className="p-6">
                  <div className="bg-slate-50 rounded-lg p-4 mb-4 border-l-4 border-slate-400">
                    <p className="text-slate-800 text-lg leading-relaxed">
                      "{response.text}"
                    </p>
                  </div>
                  <div className="flex justify-between items-center">
                    <div className="flex items-center text-sm text-slate-500">
                      <CheckCircle className="mr-1 h-4 w-4" />
                      Pronto para usar
                    </div>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => copyToClipboard(response.text, index)}
                      className="hover:bg-slate-50"
                    >
                      {copiedIndex === index ? (
                        <>
                          <CheckCircle className="mr-1 h-4 w-4 text-green-600" />
                          Copiado!
                        </>
                      ) : (
                        <>
                          <Copy className="mr-1 h-4 w-4" />
                          Copiar
                        </>
                      )}
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}

        {/* Features Section */}
        {responses.length === 0 && (
          <div className="grid md:grid-cols-3 gap-6 mt-12">
            <Card className="text-center border-0 shadow-md hover:shadow-lg transition-shadow duration-300">
              <CardContent className="p-6">
                <div className="bg-slate-100 rounded-full p-4 w-16 h-16 mx-auto mb-4 flex items-center justify-center">
                  <MessageSquare className="h-8 w-8 text-slate-700" />
                </div>
                <h3 className="font-semibold text-slate-900 mb-2">Diplomaticamente Correto</h3>
                <p className="text-slate-600 text-sm">
                  Respostas profissionais que mantêm o respeito e a cordialidade
                </p>
              </CardContent>
            </Card>

            <Card className="text-center border-0 shadow-md hover:shadow-lg transition-shadow duration-300">
              <CardContent className="p-6">
                <div className="bg-slate-100 rounded-full p-4 w-16 h-16 mx-auto mb-4 flex items-center justify-center">
                  <Users className="h-8 w-8 text-slate-700" />
                </div>
                <h3 className="font-semibold text-slate-900 mb-2">Múltiplas Opções</h3>
                <p className="text-slate-600 text-sm">
                  Diferentes abordagens para você escolher a mais adequada
                </p>
              </CardContent>
            </Card>

            <Card className="text-center border-0 shadow-md hover:shadow-lg transition-shadow duration-300">
              <CardContent className="p-6">
                <div className="bg-slate-100 rounded-full p-4 w-16 h-16 mx-auto mb-4 flex items-center justify-center">
                  <Briefcase className="h-8 w-8 text-slate-700" />
                </div>
                <h3 className="font-semibold text-slate-900 mb-2">Contexto Corporativo</h3>
                <p className="text-slate-600 text-sm">
                  Linguagem apropriada para o ambiente de trabalho
                </p>
              </CardContent>
            </Card>
          </div>
        )}
      </div>

      {/* Footer */}
      <footer className="bg-slate-900 text-white py-8 mt-16">
        <div className="max-w-4xl mx-auto px-6 text-center">
          <p className="text-slate-400">
            © 2024 Poliglota das Corporações. Transformando conflitos em conversas construtivas.
          </p>
        </div>
      </footer>
    </div>
  );
};

export default CorporateTranslator;