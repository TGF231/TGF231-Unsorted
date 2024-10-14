const gruposPredefinidos = {
    'Cabeçalho': [
        'ide > nNF',
        'emit > CNPJ',
        'dest > CNPJ',
        'total > ICMSTot > vBC',
        'total > ICMSTot > vICMS'
    ],
    'Produto': [
        'det > prod > cProd',
        'det > prod > xProd',
        'det > prod > qCom',
        'det > prod > vProd',
        'det > prod > NCM',
        'det > prod > CEST',
        'det > prod > CFOP'
    ],
    'ICMS': [
        'det > imposto > ICMS > ICMS00 > vBC',
        'det > imposto > ICMS > ICMS00 > vICMS',
        'det > imposto > ICMS > ICMS60 > vBCSTRet',
        'det > imposto > ICMS > ICMS60 > vICMSSTRet'
    ],
    'PIS/COFINS': [
        'det > imposto > PIS > PISAliq > vBC',
        'det > imposto > PIS > PISAliq > pPIS',
        'det > imposto > COFINS > COFINSAliq > vBC',
        'det > imposto > COFINS > COFINSAliq > pCOFINS'
    ],
    'Transporte': [
        'transp > modFrete',
        'transp > transporta > CNPJ',
        'transp > transporta > xNome'
    ]
};

async function processarXMLs(files) {
    const notasFiscais = [];  // Array para armazenar as notas fiscais processadas

    // Iterar sobre cada arquivo XML
    const filePromises = Array.from(files).map(file => {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = function (event) {
                const parser = new DOMParser();
                const xmlDoc = parser.parseFromString(event.target.result, "application/xml");

                // Extrair o número da nota fiscal (nNF)
                const numeroNota = xmlDoc.querySelector("ide > nNF")?.textContent || 'N/A';

                // Criar um objeto para armazenar os dados da nota fiscal
                const notaFiscal = {
                    numeroNota: numeroNota,
                    produtos: [],
                    icms: [],
                    pis: []
                    // Podemos adicionar mais seções como transporte, cabeçalho, etc.
                };

                // Extrair os dados de cada item da nota (det > prod, det > imposto > ICMS, PIS, etc.)
                const itens = xmlDoc.getElementsByTagName("det");
                Array.from(itens).forEach(item => {
                    const produto = {
                        cProd: item.querySelector("prod > cProd")?.textContent || 'N/A',
                        xProd: item.querySelector("prod > xProd")?.textContent || 'N/A',
                        vProd: item.querySelector("prod > vProd")?.textContent || 'N/A',
                        qCom: item.querySelector("prod > qCom")?.textContent || 'N/A',
                        vDesc: item.querySelector("prod > vDesc")?.textContent || 'N/A',
                        NCM: item.querySelector("prod > NCM")?.textContent || 'N/A',
                        CEST: item.querySelector("prod > CEST")?.textContent || 'N/A',
                        CFOP: item.querySelector("prod > CFOP")?.textContent || 'N/A'
                    };

                    const icms = {
                        CST: item.querySelector("imposto > ICMS > CST")?.textContent || 'N/A',
                        vBC: item.querySelector("imposto > ICMS > vBC")?.textContent || 'N/A',
                        pICMS: item.querySelector("imposto > ICMS > pICMS")?.textContent || 'N/A',
                        vICMS: item.querySelector("imposto > ICMS > vICMS")?.textContent || 'N/A',
                        vBCSTRet: item.querySelector("imposto > ICMS > vBCSTRet")?.textContent || 'N/A',
                        pST: item.querySelector("imposto > ICMS > pST")?.textContent || 'N/A',
                        vICMSSubstituto: item.querySelector("imposto > ICMS > vICMSSubstituto")?.textContent || 'N/A',
                        vICMSSTRet: item.querySelector("imposto > ICMS > vICMSSTRet")?.textContent || 'N/A'
                    };

                    const pis = {
                        CST: item.querySelector("imposto > PIS > CST")?.textContent || 'N/A',
                        vBC: item.querySelector("imposto > PIS > vBC")?.textContent || 'N/A',
                        pPIS: item.querySelector("imposto > PIS > pPIS")?.textContent || 'N/A',
                        vPIS: item.querySelector("imposto > PIS > vPIS")?.textContent || 'N/A'
                    };

                    // Adicionar o produto, ICMS e PIS aos arrays correspondentes dentro da nota
                    notaFiscal.produtos.push(produto);
                    notaFiscal.icms.push(icms);
                    notaFiscal.pis.push(pis);
                });

                // Adicionar a nota fiscal ao array principal
                notasFiscais.push(notaFiscal);
                resolve();
            };
            reader.onerror = reject;
            reader.readAsText(file);
        });
    });

    await Promise.all(filePromises);  // Aguardar todos os arquivos serem processados

    return notasFiscais;  // Retorna o array contendo os dados das notas fiscais
}
