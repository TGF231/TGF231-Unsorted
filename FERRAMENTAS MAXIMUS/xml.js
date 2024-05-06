const xmlFileInput = document.getElementById('xmlFileInput');
const label = document.querySelector('.file-label');
const span = label.querySelector('span');
const aliqtrib = parseFloat(document.getElementById('aliqtribInput').value);
const originalInnerHTML = span.innerHTML;

// Defina a altura inicial para 300px
label.style.height = '80px';

// Função para atualizar a altura
function updateHeight(heightValue) {
	label.style.height = heightValue;
}

// Função para atualizar o tamanho da fonte
function updateFontSize(fontSize) {
	span.style.fontSize = fontSize;
}

function delay(callback, delayTime) {
	setTimeout(callback, delayTime);
}

// Adicione um ouvinte de eventos para capturar a seleção de arquivo no elemento de entrada de arquivo
xmlFileInput.addEventListener('change', function () {
	handleChange(xmlFileInput.files);
});

// Função para tratar a seleção de arquivo
function handleChange(files) {
	if (files.length > 0) {
		let fileListText;

		// Se houver mais de um arquivo, exiba a quantidade, caso contrário, exiba a lista de nomes de arquivo
		if (files.length > 1) {
			fileListText = `${files.length} ARQUIVOS SELECIONADOS`;
		} else {
			fileListText = 'ARQUIVO SELECIONADO: ' + files[0].name;
		}

		// Atualize o HTML do rótulo com o texto apropriado
		span.innerHTML = fileListText;

<<<<<<< HEAD
		// Atualize a altura para '50px' após a seleção de arquivo
		updateHeight('70px');
=======
		// Atualize a altura para '60px' após a seleção de arquivo
		updateHeight('40px');
>>>>>>> 5100565f66bb21ffdbc1f65ada97c01f00988632

		// Verifique o tamanho do nome do arquivo
		if (files[0].name.length > 35) {
			// Se o nome do arquivo for maior que 35 caracteres, reduza o tamanho da fonte
			updateFontSize('14pt');
			updateHeight('60px');
		} else {
			// Caso contrário, mantenha o tamanho de fonte padrão
			updateFontSize('22pt');
		}
	} else {
		span.innerHTML = 'CLIQUE PARA SELECIONAR SEU(S) XML(S)';

		// Restaure a altura padrão (60px) após a remoção do arquivo
		updateHeight('60px');
		// Restaure o tamanho de fonte padrão
		updateFontSize('22pt');
	}
}

// Adicione ouvintes de eventos para permitir arrastar e soltar na área do rótulo
label.addEventListener('dragenter', function (e) {
	e.preventDefault();
	e.stopPropagation();
	label.classList.add('dragover');
	span.innerHTML = 'SOLTE O(S) ARQUIVO(S) AQUI';
});

label.addEventListener('dragover', function (e) {
	e.preventDefault();
	e.stopPropagation();
	span.innerHTML = 'SOLTE O(S) ARQUIVO(S) AQUI';
});

label.addEventListener('dragleave', function (e) {
	e.preventDefault();
	e.stopPropagation();
	const rect = label.getBoundingClientRect();
	if (
		e.clientX < rect.left ||
		e.clientX > rect.right ||
		e.clientY < rect.top ||
		e.clientY > rect.bottom
	) {
		label.classList.remove('dragover');
		span.innerHTML = originalInnerHTML;
	}
});

label.addEventListener('drop', function (e) {
	e.preventDefault();
	e.stopPropagation();
	label.classList.remove('dragover');

	const droppedFiles = e.dataTransfer.files;

	// Atualize a altura para '300px' após o processamento dos arquivos
	updateHeight('60px');

	// Atualize a função 'change' para ser chamada aqui também com os arquivos soltos
	handleChange(droppedFiles);
});

function updateHeight(height) {
	// Sua lógica para atualizar a altura
}

function handleChange(files) {
	// Sua lógica para lidar com os arquivos
}

function delay(callback, time = 200) {
	setTimeout(callback, time);
}

function updateHeight(height) {
	// Sua lógica para atualizar a altura
}

function handleChange(files) {
	// Sua lógica para lidar com os arquivos
}


function showLoader() {
	const loader = document.getElementById('loader');
	loader.style.display = 'block';
}

// Função para ocultar a barra de carregamento
function hideLoader() {
	const loader = document.getElementById('loader');
	loader.style.display = 'none';
}

function showResults(displayValue = 'inline') {
	const resultElements = document.querySelectorAll('.result');
	for (const element of resultElements) {
		element.style.display = displayValue;
	}
}

function showresultvalues(displayValue = 'inline') {
	const resultElements = document.querySelectorAll('.resultvalues');
	for (const element of resultElements) {
		element.style.display = displayValue;
	}
}

function hideWithLoader(elementId) {
	const loader = document.getElementById('loader');
	const element = document.getElementById(elementId);

	if (loader.style.display === 'block') {
		element.style.display = 'none';
	}
}

function showAfterLoader(elementId) {
	const loader = document.getElementById('loader');
	const element = document.getElementById(elementId);

	const checkLoader = () => {
		if (loader.style.display === 'block') {
			// O loader ainda está ativo, verifica novamente em 100ms
			setTimeout(checkLoader, 100);
		} else {
			// O loader foi ocultado, então exiba o elemento
			element.style.display = 'block';
		}
	};

	// Inicialmente, verifique se o loader foi ocultado
	checkLoader();
}

function calculateall() {
	const aliqtrib = parseFloat(document.getElementById('aliqtribInput').value);
	showLoader(); // Mostra a barra de carregamento
	showResults('none'); // Ocultar a classe "result"
	showresultvalues('none'); // Ocultar a classe "resultvalues"
	hideWithLoader('selectors');
	const promises = []
	promises.push(calculateTotalicms('result1', 'vBC'));
	promises.push(calculateTotalicms('result2', 'vICMS'));
	promises.push(calculateTotalicms('result3', 'vBCST'));
	promises.push(calculateTotalicms('result4', 'vST'));
	promises.push(calculateTotalpc('result5', 'PISAliq', 'vBC'));
	promises.push(calculateTotalpc('result6', 'PISAliq', 'vPIS'));
	promises.push(calculateTotalpc('result7', 'COFINSAliq', 'vBC'));
	promises.push(calculateTotalpc('result8', 'COFINSAliq', 'vCOFINS'));
	promises.push(calculateTotalpc('result9', 'prod', 'vProd'));
	promises.push(calculateTotalpc('result10', 'ICMSTot', 'vDesc'));
	promises.push(calculateTotalpc('result11', 'ICMSTot', 'vNF'));
	promises.push(calculateTotalvol('result12'));
	// Defina o tempo mínimo de exibição do loader (1 segundo)
	setTimeout(() => {
		Promise.all(promises)
			.then(() => {
				// Após o término do cálculo, oculte a barra de carregamento e mostre os resultados
				hideLoader();
				showResults('inline');
			})
			.catch((error) => {
				console.error(error);
				hideLoader();
			});
		showAfterLoader('selectors');
	}, 1000); // Tempo mínimo de 1 segundo
}

//CALCULANDO VALOR ICMS (retorna uma Promise)
function calculateTotalicms(resultDivId, tagName) {
	return new Promise((resolve, reject) => {
		const xmlFileInput = document.getElementById('xmlFileInput');
		const resultDiv = document.getElementById(resultDivId);
		let total = 0;
		if (xmlFileInput.files.length === 0) {
			resultDiv.innerHTML = 'R$ 0.00';
			resolve(); // Resolve a Promise imediatamente se não houver arquivos
		} else {
			const promises = [];

			for (const file of xmlFileInput.files) {
				promises.push(
					new Promise((resolveFile, rejectFile) => {
						const reader = new FileReader();
						reader.onload = function (event) {
							const xmlString = event.target.result;
							const parser = new DOMParser();
							const xmlDoc = parser.parseFromString(xmlString, 'text/xml');
							const vElements = xmlDoc.getElementsByTagName(tagName);

							for (const vElement of vElements) {
								if (vElement.parentNode.nodeName === 'ICMS00' || vElement.parentNode.nodeName === 'ICMS10' || vElement.parentNode.nodeName === 'ICMS20' || vElement.parentNode.nodeName === 'ICMS30' || vElement.parentNode.nodeName === 'ICMS70' || vElement.parentNode.nodeName === 'ICMS90' || vElement.parentNode.nodeName === 'ICMSN101' || vElement.parentNode.nodeName === 'ICMSN102') {
									const vValue = parseFloat(vElement.textContent);
									if (!isNaN(vValue)) {
										total += vValue;
									}
								}
							}

							resolveFile(); // Resolve a Promise do arquivo após o processamento
						};
						reader.readAsText(file);
					})
				);
			}

			Promise.all(promises)
				.then(() => {
					resultDiv.innerHTML = `R$ ${total.toFixed(2)}`;
					resolve(); // Resolva a Promise principal após o término de todos os arquivos
				})
				.catch(reject);
		}
	});
}

//CALCULANDO VALOR PIS E COFINS (retorna uma Promise)
function calculateTotalpc(resultDivId, parentTagName, tagName) {
	return new Promise((resolve, reject) => {
		const xmlFileInput = document.getElementById('xmlFileInput');
		const resultDiv = document.getElementById(resultDivId);
		let total = 0;
		if (xmlFileInput.files.length === 0) {
			resultDiv.innerHTML = 'R$ 0.00';
			resolve(); // Resolve a Promise imediatamente se não houver arquivos
		} else {
			const promises = [];

			for (const file of xmlFileInput.files) {
				promises.push(
					new Promise((resolveFile, rejectFile) => {
						const reader = new FileReader();
						reader.onload = function (event) {
							const xmlString = event.target.result;
							const parser = new DOMParser();
							const xmlDoc = parser.parseFromString(xmlString, 'text/xml');
							const vElements = xmlDoc.getElementsByTagName(tagName);

							for (const vElement of vElements) {
								if (vElement.parentNode.nodeName === parentTagName) {
									const vValue = parseFloat(vElement.textContent);
									if (!isNaN(vValue)) {
										total += vValue;
									}
								}
							}

							resolveFile(); // Resolve a Promise do arquivo após o processamento
						};
						reader.readAsText(file);
					})
				);
			}

			Promise.all(promises)
				.then(() => {
					resultDiv.innerHTML = `R$ ${total.toFixed(2)}`;
					resolve(); // Resolva a Promise principal após o término de todos os arquivos
				})
				.catch(reject);
		}
	});
}

//CALCULANDO VALOR TRIB (retorna uma Promise)
function calculateTotaltrib(resultDivId) {
	return new Promise((resolve, reject) => {
		const xmlFileInput = document.getElementById('xmlFileInput');
		const resultDiv = document.getElementById(resultDivId);
		let total = 0;

		if (xmlFileInput.files.length === 0) {
			resultDiv.textContent = 'R$ 0.00';
			resolve(); // Resolve a Promise imediatamente se não houver arquivos
		} else {
			const promises = []

			for (const file of xmlFileInput.files) {
				promises.push(
					new Promise((resolveFile, rejectFile) => {
						const reader = new FileReader();
						reader.onload = function (event) {
							const xmlString = event.target.result;
							const parser = new DOMParser();
							const xmlDoc = parser.parseFromString(xmlString, 'text/xml');
							const vbcElements = xmlDoc.getElementsByTagName('vNF');

							for (const vbcElement of vbcElements) {
								if (vbcElement.parentNode.nodeName === 'ICMSTot') {
									const vbcValue = parseFloat(vbcElement.textContent);
									if (!isNaN(vbcValue)) {
										total += vbcValue * aliqtrib; // Use the aliqtrib value here
									}
								}
							}

							resolveFile(); // Resolve a Promise do arquivo após o processamento
						};
						reader.readAsText(file);
					})
				);
			}

			Promise.all(promises)
				.then(() => {
					resultDiv.innerHTML = `R$ ${total.toFixed(2)}`;
					resolve(); // Resolva a Promise principal após o término de todos os arquivos
				})
				.catch(reject);
		}
	});
}

//CALCULANDO VALOR VOL (retorna uma Promise)
function calculateTotalvol(resultDivId) {
	return new Promise((resolve, reject) => {
		const xmlFileInput = document.getElementById('xmlFileInput');
		const resultDiv = document.getElementById(resultDivId);
		let total = 0;

		if (xmlFileInput.files.length === 0) {
			resultDiv.textContent = '0000';
			resolve(); // Resolve a Promise imediatamente se não houver arquivos
		} else {
			const promises = [];

			for (const file of xmlFileInput.files) {
				promises.push(
					new Promise((resolveFile, rejectFile) => {
						const reader = new FileReader();
						reader.onload = function (event) {
							const xmlString = event.target.result;
							const parser = new DOMParser();
							const xmlDoc = parser.parseFromString(xmlString, 'text/xml');
							const vbcElements = xmlDoc.getElementsByTagName('qCom');

							for (const vbcElement of vbcElements) {
								if (vbcElement.parentNode.nodeName === 'prod') {
									const vbcValue = parseFloat(vbcElement.textContent);
									if (!isNaN(vbcValue)) {
										// Arredondar para 1
										total += Math.round(vbcValue);
									}
								}
							}

							resolveFile(); // Resolve a Promise do arquivo após o processamento
						};
						reader.readAsText(file);
					})
				);
			}

			Promise.all(promises)
				.then(() => {
					resultDiv.innerHTML = `${total.toFixed(0)}`;
					resolve(); // Resolva a Promise principal após o término de todos os arquivos
				})
				.catch(reject);
		}
	});
}

function showResultValues() {
	const resultValueElements = document.querySelectorAll('.resultvalues');
	for (const element of resultValueElements) {
		element.style.display = 'inline';
	}
}

document.getElementById('verificarButton').addEventListener('click', function () {
	const loader = document.getElementById('loader');
	showResults('none'); // Ocultar a classe "result"

	// Ocultar a classe ".resultvalues" e o ID "selectors"
	const resultValuesDiv = document.querySelector('.resultvalues');
	const selectorsDiv = document.getElementById('selectors');
	resultValuesDiv.style.display = 'none';
	selectorsDiv.style.display = 'none';

	loader.style.display = 'block'; // Exibir o loader

	const xmlFileInput = document.getElementById('xmlFileInput');
	const fileList = xmlFileInput.files;
	const resultList = document.querySelector('.resultvalues');
	resultList.innerHTML = ''; // Limpar resultados anteriores

	if (fileList.length === 0) {
		resultList.textContent = 'Nenhum arquivo selecionado.';
		setTimeout(() => {
			loader.style.display = 'none'; // Ocultar o loader após o atraso
			// Exibir a classe ".resultvalues" e o ID "selectors" novamente
			resultValuesDiv.style.display = 'block';
			selectorsDiv.style.display = 'block';
		}, 1000); // Tempo mínimo de 1 segundo
		return;
	}

	// Criar um título
	const h2Element = document.createElement('h2');
	h2Element.textContent = 'Tabela de Resultados';

	// Criar uma tabela
	const table = document.createElement('table');
	const thead = document.createElement('thead');
	const tbody = document.createElement('tbody');

	const headRow = thead.insertRow();
	const nfHeader = document.createElement('th');
	nfHeader.textContent = 'NÚMERO DA NF';
	const codigoHeader = document.createElement('th');
	codigoHeader.textContent = 'CÓDIGO';
	const nomeHeader = document.createElement('th');
	nomeHeader.textContent = 'DESCRIÇÃO';
	const tagZeradaHeader = document.createElement('th');
	tagZeradaHeader.textContent = 'SITUAÇÃO';

	headRow.appendChild(nfHeader); // Adicione "Número da NF" como a primeira coluna
	headRow.appendChild(codigoHeader);
	headRow.appendChild(nomeHeader);
	headRow.appendChild(tagZeradaHeader);

	table.appendChild(thead);
	table.appendChild(tbody);

	for (const file of fileList) {
		const reader = new FileReader();

		reader.onload = function (event) {
			const xmlString = event.target.result;
			const parser = new DOMParser();
			const xmlDoc = parser.parseFromString(xmlString, 'text/xml');

			const produtos = xmlDoc.querySelectorAll('det');
			const nf = xmlDoc.querySelector('nNF').textContent; // Obtém o número da NF

			produtos.forEach((produto) => {
				const pPIS = produto.querySelector('PISAliq pPIS');
				const pCOFINS = produto.querySelector('COFINSAliq pCOFINS');
				const cProd = produto.querySelector('cProd').textContent;
				const xProd = produto.querySelector('xProd').textContent;

				let tagZerada = '';

				if (
					(pPIS && pPIS.textContent === '0.00') &&
					(pCOFINS && pCOFINS.textContent === '0.00')
				) {
					tagZerada = 'ALÍQUOTAS PIS E COFINS ZERADAS';
				} else if (pPIS && pPIS.textContent === '0.00') {
					tagZerada = 'ALÍQUOTA PIS ZERADA';
				} else if (pCOFINS && pCOFINS.textContent === '0.00') {
					tagZerada = 'ALÍQUOTA COFINS ZERADA';
				}

				// Criar uma nova linha na tabela
				const row = tbody.insertRow();
				const nfCell = row.insertCell(0);
				const codigoCell = row.insertCell(1);
				const nomeCell = row.insertCell(2);
				const tagZeradaCell = row.insertCell(3);

				codigoCell.textContent = cProd;
				nomeCell.textContent = xProd;
				tagZeradaCell.textContent = tagZerada || 'ALÍQUOTA INSERIDA CORRETAMENTE'; // Mostra 'Nenhuma' se nada estiver zerado
				nfCell.textContent = nf; // Exibe o número da NF

				// Ocultar o loader após o processamento
				setTimeout(() => {
					loader.style.display = 'none';
					// Exibir a classe ".resultvalues" e o ID "selectors" novamente
					resultValuesDiv.style.display = 'block';
					selectorsDiv.style.display = 'block';
				}, 1000); // Tempo mínimo de 1 segundo
			});
		};

		reader.readAsText(file);
	}

	// Substituir os resultados anteriores pela tabela
	resultList.innerHTML = '';
	resultList.appendChild(h2Element);
	resultList.appendChild(table);
});