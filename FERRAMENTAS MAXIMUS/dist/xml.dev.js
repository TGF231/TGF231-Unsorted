"use strict";

//Data de modificação 14/10/2023
var xmlFileInput = document.getElementById('xmlFileInput');
var label = document.querySelector('.file-label');
var span = label.querySelector('span'); // Defina o height inicial para 40vh

label.style.height = '40vh'; // Função para atualizar o height

function updateHeight(heightValue) {
  label.style.height = heightValue;
} // Função para atualizar o font-size


function updateFontSize(fontSize) {
  span.style.fontSize = fontSize;
}

function delay(callback, delayTime) {
  setTimeout(callback, delayTime);
} // Adicione um ouvinte de eventos para capturar a seleção de arquivo no elemento de entrada de arquivo


xmlFileInput.addEventListener('change', function () {
  handleChange(xmlFileInput.files);
}); // Função para tratar a seleção de arquivo

function handleChange(files) {
  if (files.length > 0) {
    var fileListText; // Se houver mais de um arquivo, exiba a quantidade, caso contrário, exiba a lista de nomes de arquivo

    if (files.length > 1) {
      fileListText = "".concat(files.length, " ARQUIVOS SELECIONADOS");
    } else {
      fileListText = 'ARQUIVO SELECIONADO: ' + files[0].name;
    } // Atualize o HTML do rótulo com o texto apropriado


    span.innerHTML = fileListText; // Atualize a altura para '8vh' após a seleção de arquivo

    updateHeight('8vh'); // Verifique o tamanho do nome do arquivo

    if (files[0].name.length > 35) {
      // Se o nome do arquivo for maior que 35 caracteres, reduza o font-size
      updateFontSize('1svw');
    } else {
      // Caso contrário, mantenha o font-size padrão
      updateFontSize('2svw');
    }
  } else {
    span.innerHTML = 'ARRASTE SEUS ARQUIVOS AQUI<br>OU<br>CLIQUE PARA SELECIONAR'; // Restaure a altura padrão (40vh) após a remoção do arquivo

    updateHeight('40vh'); // Restaure o font-size padrão

    updateFontSize('2svw');
  }
} // Adicione ouvintes de eventos para permitir arrastar e soltar na área do rótulo


label.addEventListener('dragenter', function (e) {
  e.preventDefault();
  e.stopPropagation();
  label.classList.add('dragover');
  span.innerHTML = 'SOLTE O(S) ARQUIVO(S) AQUI';
});
label.addEventListener('dragover', function (e) {
  e.preventDefault();
  e.stopPropagation();
});
label.addEventListener('dragleave', function (e) {
  var _this = this;

  e.preventDefault();
  e.stopPropagation();
  label.classList.add('normal');
  label.classList.remove('dragover');
  delay(function () {
    if (!_this.classList.contains('dragover')) {
      span.innerHTML = 'ARRASTE SEUS ARQUIVOS AQUI<br>OU<br>CLIQUE PARA SELECIONAR';
    }
  });
});
label.addEventListener('drop', function (e) {
  e.preventDefault();
  e.stopPropagation();
  this.classList.remove('dragover');
  var droppedFiles = e.dataTransfer.files; // Atualize o height para '8svh' após o processamento dos arquivos

  updateHeight('8svh'); // Atualize a função 'change' para ser chamada aqui também com os arquivos soltos

  handleChange(droppedFiles);
});

function showLoader() {
  var loader = document.getElementById('loader');
  loader.style.display = 'block';
} // Função para ocultar a barra de carregamento


function hideLoader() {
  var loader = document.getElementById('loader');
  loader.style.display = 'none';
}

function showResults() {
  var displayValue = arguments.length > 0 && arguments[0] !== undefined ? arguments[0] : 'inline';
  var resultElements = document.querySelectorAll('.result');
  var _iteratorNormalCompletion = true;
  var _didIteratorError = false;
  var _iteratorError = undefined;

  try {
    for (var _iterator = resultElements[Symbol.iterator](), _step; !(_iteratorNormalCompletion = (_step = _iterator.next()).done); _iteratorNormalCompletion = true) {
      var element = _step.value;
      element.style.display = displayValue;
    }
  } catch (err) {
    _didIteratorError = true;
    _iteratorError = err;
  } finally {
    try {
      if (!_iteratorNormalCompletion && _iterator["return"] != null) {
        _iterator["return"]();
      }
    } finally {
      if (_didIteratorError) {
        throw _iteratorError;
      }
    }
  }
}

function showresultvalues() {
  var displayValue = arguments.length > 0 && arguments[0] !== undefined ? arguments[0] : 'inline';
  var resultElements = document.querySelectorAll('.resultvalues');
  var _iteratorNormalCompletion2 = true;
  var _didIteratorError2 = false;
  var _iteratorError2 = undefined;

  try {
    for (var _iterator2 = resultElements[Symbol.iterator](), _step2; !(_iteratorNormalCompletion2 = (_step2 = _iterator2.next()).done); _iteratorNormalCompletion2 = true) {
      var element = _step2.value;
      element.style.display = displayValue;
    }
  } catch (err) {
    _didIteratorError2 = true;
    _iteratorError2 = err;
  } finally {
    try {
      if (!_iteratorNormalCompletion2 && _iterator2["return"] != null) {
        _iterator2["return"]();
      }
    } finally {
      if (_didIteratorError2) {
        throw _iteratorError2;
      }
    }
  }
}

function hideWithLoader(elementId) {
  var loader = document.getElementById('loader');
  var element = document.getElementById(elementId);

  if (loader.style.display === 'block') {
    element.style.display = 'none';
  }
}

function showAfterLoader(elementId) {
  var loader = document.getElementById('loader');
  var element = document.getElementById(elementId);

  var checkLoader = function checkLoader() {
    if (loader.style.display === 'block') {
      // O loader ainda está ativo, verifica novamente em 100ms
      setTimeout(checkLoader, 100);
    } else {
      // O loader foi ocultado, então exiba o elemento
      element.style.display = 'block';
    }
  }; // Inicialmente, verifique se o loader foi ocultado


  checkLoader();
}

function calculateall() {
  showLoader(); // Mostra a barra de carregamento

  showResults('none'); // Ocultar a classe "result"

  showresultvalues('none'); // Ocultar a classe "resultvalues"

  hideWithLoader('selectors');
  var promises = [];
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
  promises.push(calculateTotaltrib('result12'));
  promises.push(calculateTotalvol('result13')); // Defina o tempo mínimo de exibição do loader (1 segundo)

  setTimeout(function () {
    Promise.all(promises).then(function () {
      // Após o término do cálculo, oculte a barra de carregamento e mostre os resultados
      hideLoader();
      showResults('inline');
    })["catch"](function (error) {
      console.error(error);
      hideLoader();
    });
    showAfterLoader('selectors');
  }, 1000); // Tempo mínimo de 1 segundo
} //CALCULANDO VALOR ICMS (retorna uma Promise)


function calculateTotalicms(resultDivId, tagName) {
  return new Promise(function (resolve, reject) {
    var xmlFileInput = document.getElementById('xmlFileInput');
    var resultDiv = document.getElementById(resultDivId);
    var total = 0;

    if (xmlFileInput.files.length === 0) {
      resultDiv.innerHTML = 'R$ 0.00';
      resolve(); // Resolve a Promise imediatamente se não houver arquivos
    } else {
      var promises = [];
      var _iteratorNormalCompletion3 = true;
      var _didIteratorError3 = false;
      var _iteratorError3 = undefined;

      try {
        var _loop = function _loop() {
          var file = _step3.value;
          promises.push(new Promise(function (resolveFile, rejectFile) {
            var reader = new FileReader();

            reader.onload = function (event) {
              var xmlString = event.target.result;
              var parser = new DOMParser();
              var xmlDoc = parser.parseFromString(xmlString, 'text/xml');
              var vElements = xmlDoc.getElementsByTagName(tagName);
              var _iteratorNormalCompletion4 = true;
              var _didIteratorError4 = false;
              var _iteratorError4 = undefined;

              try {
                for (var _iterator4 = vElements[Symbol.iterator](), _step4; !(_iteratorNormalCompletion4 = (_step4 = _iterator4.next()).done); _iteratorNormalCompletion4 = true) {
                  var vElement = _step4.value;

                  if (vElement.parentNode.nodeName === 'ICMS00' || vElement.parentNode.nodeName === 'ICMS10' || vElement.parentNode.nodeName === 'ICMS20' || vElement.parentNode.nodeName === 'ICMS30' || vElement.parentNode.nodeName === 'ICMS70' || vElement.parentNode.nodeName === 'ICMS90') {
                    var vValue = parseFloat(vElement.textContent);

                    if (!isNaN(vValue)) {
                      total += vValue;
                    }
                  }
                }
              } catch (err) {
                _didIteratorError4 = true;
                _iteratorError4 = err;
              } finally {
                try {
                  if (!_iteratorNormalCompletion4 && _iterator4["return"] != null) {
                    _iterator4["return"]();
                  }
                } finally {
                  if (_didIteratorError4) {
                    throw _iteratorError4;
                  }
                }
              }

              resolveFile(); // Resolve a Promise do arquivo após o processamento
            };

            reader.readAsText(file);
          }));
        };

        for (var _iterator3 = xmlFileInput.files[Symbol.iterator](), _step3; !(_iteratorNormalCompletion3 = (_step3 = _iterator3.next()).done); _iteratorNormalCompletion3 = true) {
          _loop();
        }
      } catch (err) {
        _didIteratorError3 = true;
        _iteratorError3 = err;
      } finally {
        try {
          if (!_iteratorNormalCompletion3 && _iterator3["return"] != null) {
            _iterator3["return"]();
          }
        } finally {
          if (_didIteratorError3) {
            throw _iteratorError3;
          }
        }
      }

      Promise.all(promises).then(function () {
        resultDiv.innerHTML = "R$ ".concat(total.toFixed(2));
        resolve(); // Resolva a Promise principal após o término de todos os arquivos
      })["catch"](reject);
    }
  });
} //CALCULANDO VALOR PIS E COFINS (retorna uma Promise)


function calculateTotalpc(resultDivId, parentTagName, tagName) {
  return new Promise(function (resolve, reject) {
    var xmlFileInput = document.getElementById('xmlFileInput');
    var resultDiv = document.getElementById(resultDivId);
    var total = 0;

    if (xmlFileInput.files.length === 0) {
      resultDiv.innerHTML = 'R$ 0.00';
      resolve(); // Resolve a Promise imediatamente se não houver arquivos
    } else {
      var promises = [];
      var _iteratorNormalCompletion5 = true;
      var _didIteratorError5 = false;
      var _iteratorError5 = undefined;

      try {
        var _loop2 = function _loop2() {
          var file = _step5.value;
          promises.push(new Promise(function (resolveFile, rejectFile) {
            var reader = new FileReader();

            reader.onload = function (event) {
              var xmlString = event.target.result;
              var parser = new DOMParser();
              var xmlDoc = parser.parseFromString(xmlString, 'text/xml');
              var vElements = xmlDoc.getElementsByTagName(tagName);
              var _iteratorNormalCompletion6 = true;
              var _didIteratorError6 = false;
              var _iteratorError6 = undefined;

              try {
                for (var _iterator6 = vElements[Symbol.iterator](), _step6; !(_iteratorNormalCompletion6 = (_step6 = _iterator6.next()).done); _iteratorNormalCompletion6 = true) {
                  var vElement = _step6.value;

                  if (vElement.parentNode.nodeName === parentTagName) {
                    var vValue = parseFloat(vElement.textContent);

                    if (!isNaN(vValue)) {
                      total += vValue;
                    }
                  }
                }
              } catch (err) {
                _didIteratorError6 = true;
                _iteratorError6 = err;
              } finally {
                try {
                  if (!_iteratorNormalCompletion6 && _iterator6["return"] != null) {
                    _iterator6["return"]();
                  }
                } finally {
                  if (_didIteratorError6) {
                    throw _iteratorError6;
                  }
                }
              }

              resolveFile(); // Resolve a Promise do arquivo após o processamento
            };

            reader.readAsText(file);
          }));
        };

        for (var _iterator5 = xmlFileInput.files[Symbol.iterator](), _step5; !(_iteratorNormalCompletion5 = (_step5 = _iterator5.next()).done); _iteratorNormalCompletion5 = true) {
          _loop2();
        }
      } catch (err) {
        _didIteratorError5 = true;
        _iteratorError5 = err;
      } finally {
        try {
          if (!_iteratorNormalCompletion5 && _iterator5["return"] != null) {
            _iterator5["return"]();
          }
        } finally {
          if (_didIteratorError5) {
            throw _iteratorError5;
          }
        }
      }

      Promise.all(promises).then(function () {
        resultDiv.innerHTML = "R$ ".concat(total.toFixed(2));
        resolve(); // Resolva a Promise principal após o término de todos os arquivos
      })["catch"](reject);
    }
  });
} //CALCULANDO VALOR TRIB (retorna uma Promise)


function calculateTotaltrib(resultDivId) {
  return new Promise(function (resolve, reject) {
    var xmlFileInput = document.getElementById('xmlFileInput');
    var resultDiv = document.getElementById(resultDivId);
    var total = 0;

    if (xmlFileInput.files.length === 0) {
      resultDiv.textContent = 'R$ 0.00';
      resolve(); // Resolve a Promise imediatamente se não houver arquivos
    } else {
      var promises = [];
      var _iteratorNormalCompletion7 = true;
      var _didIteratorError7 = false;
      var _iteratorError7 = undefined;

      try {
        var _loop3 = function _loop3() {
          var file = _step7.value;
          promises.push(new Promise(function (resolveFile, rejectFile) {
            var reader = new FileReader();

            reader.onload = function (event) {
              var xmlString = event.target.result;
              var parser = new DOMParser();
              var xmlDoc = parser.parseFromString(xmlString, 'text/xml');
              var vbcElements = xmlDoc.getElementsByTagName('vNF');
              var _iteratorNormalCompletion8 = true;
              var _didIteratorError8 = false;
              var _iteratorError8 = undefined;

              try {
                for (var _iterator8 = vbcElements[Symbol.iterator](), _step8; !(_iteratorNormalCompletion8 = (_step8 = _iterator8.next()).done); _iteratorNormalCompletion8 = true) {
                  var vbcElement = _step8.value;

                  if (vbcElement.parentNode.nodeName === 'ICMSTot') {
                    var vbcValue = parseFloat(vbcElement.textContent);

                    if (!isNaN(vbcValue)) {
                      total += vbcValue * 0.324123;
                    }
                  }
                }
              } catch (err) {
                _didIteratorError8 = true;
                _iteratorError8 = err;
              } finally {
                try {
                  if (!_iteratorNormalCompletion8 && _iterator8["return"] != null) {
                    _iterator8["return"]();
                  }
                } finally {
                  if (_didIteratorError8) {
                    throw _iteratorError8;
                  }
                }
              }

              resolveFile(); // Resolve a Promise do arquivo após o processamento
            };

            reader.readAsText(file);
          }));
        };

        for (var _iterator7 = xmlFileInput.files[Symbol.iterator](), _step7; !(_iteratorNormalCompletion7 = (_step7 = _iterator7.next()).done); _iteratorNormalCompletion7 = true) {
          _loop3();
        }
      } catch (err) {
        _didIteratorError7 = true;
        _iteratorError7 = err;
      } finally {
        try {
          if (!_iteratorNormalCompletion7 && _iterator7["return"] != null) {
            _iterator7["return"]();
          }
        } finally {
          if (_didIteratorError7) {
            throw _iteratorError7;
          }
        }
      }

      Promise.all(promises).then(function () {
        resultDiv.innerHTML = "R$ ".concat(total.toFixed(2));
        resolve(); // Resolva a Promise principal após o término de todos os arquivos
      })["catch"](reject);
    }
  });
} //CALCULANDO VALOR VOL (retorna uma Promise)


function calculateTotalvol(resultDivId) {
  return new Promise(function (resolve, reject) {
    var xmlFileInput = document.getElementById('xmlFileInput');
    var resultDiv = document.getElementById(resultDivId);
    var total = 0;

    if (xmlFileInput.files.length === 0) {
      resultDiv.textContent = '0000';
      resolve(); // Resolve a Promise imediatamente se não houver arquivos
    } else {
      var promises = [];
      var _iteratorNormalCompletion9 = true;
      var _didIteratorError9 = false;
      var _iteratorError9 = undefined;

      try {
        var _loop4 = function _loop4() {
          var file = _step9.value;
          promises.push(new Promise(function (resolveFile, rejectFile) {
            var reader = new FileReader();

            reader.onload = function (event) {
              var xmlString = event.target.result;
              var parser = new DOMParser();
              var xmlDoc = parser.parseFromString(xmlString, 'text/xml');
              var vbcElements = xmlDoc.getElementsByTagName('qCom');
              var _iteratorNormalCompletion10 = true;
              var _didIteratorError10 = false;
              var _iteratorError10 = undefined;

              try {
                for (var _iterator10 = vbcElements[Symbol.iterator](), _step10; !(_iteratorNormalCompletion10 = (_step10 = _iterator10.next()).done); _iteratorNormalCompletion10 = true) {
                  var vbcElement = _step10.value;

                  if (vbcElement.parentNode.nodeName === 'prod') {
                    var vbcValue = parseFloat(vbcElement.textContent);

                    if (!isNaN(vbcValue)) {
                      // Arredondar para 1
                      total += Math.round(vbcValue);
                    }
                  }
                }
              } catch (err) {
                _didIteratorError10 = true;
                _iteratorError10 = err;
              } finally {
                try {
                  if (!_iteratorNormalCompletion10 && _iterator10["return"] != null) {
                    _iterator10["return"]();
                  }
                } finally {
                  if (_didIteratorError10) {
                    throw _iteratorError10;
                  }
                }
              }

              resolveFile(); // Resolve a Promise do arquivo após o processamento
            };

            reader.readAsText(file);
          }));
        };

        for (var _iterator9 = xmlFileInput.files[Symbol.iterator](), _step9; !(_iteratorNormalCompletion9 = (_step9 = _iterator9.next()).done); _iteratorNormalCompletion9 = true) {
          _loop4();
        }
      } catch (err) {
        _didIteratorError9 = true;
        _iteratorError9 = err;
      } finally {
        try {
          if (!_iteratorNormalCompletion9 && _iterator9["return"] != null) {
            _iterator9["return"]();
          }
        } finally {
          if (_didIteratorError9) {
            throw _iteratorError9;
          }
        }
      }

      Promise.all(promises).then(function () {
        resultDiv.innerHTML = "".concat(total.toFixed(0));
        resolve(); // Resolva a Promise principal após o término de todos os arquivos
      })["catch"](reject);
    }
  });
}

function showResultValues() {
  var resultValueElements = document.querySelectorAll('.resultvalues');
  var _iteratorNormalCompletion11 = true;
  var _didIteratorError11 = false;
  var _iteratorError11 = undefined;

  try {
    for (var _iterator11 = resultValueElements[Symbol.iterator](), _step11; !(_iteratorNormalCompletion11 = (_step11 = _iterator11.next()).done); _iteratorNormalCompletion11 = true) {
      var element = _step11.value;
      element.style.display = 'inline';
    }
  } catch (err) {
    _didIteratorError11 = true;
    _iteratorError11 = err;
  } finally {
    try {
      if (!_iteratorNormalCompletion11 && _iterator11["return"] != null) {
        _iterator11["return"]();
      }
    } finally {
      if (_didIteratorError11) {
        throw _iteratorError11;
      }
    }
  }
}

document.getElementById('verificarButton').addEventListener('click', function () {
  var loader = document.getElementById('loader');
  showResults('none'); // Ocultar a classe "result"
  // Ocultar a classe ".resultvalues" e o ID "selectors"

  var resultValuesDiv = document.querySelector('.resultvalues');
  var selectorsDiv = document.getElementById('selectors');
  resultValuesDiv.style.display = 'none';
  selectorsDiv.style.display = 'none';
  loader.style.display = 'block'; // Exibir o loader

  var xmlFileInput = document.getElementById('xmlFileInput');
  var fileList = xmlFileInput.files;
  var resultList = document.querySelector('.resultvalues');
  resultList.innerHTML = ''; // Limpar resultados anteriores

  if (fileList.length === 0) {
    resultList.textContent = 'Nenhum arquivo selecionado.';
    setTimeout(function () {
      loader.style.display = 'none'; // Ocultar o loader após o atraso
      // Exibir a classe ".resultvalues" e o ID "selectors" novamente

      resultValuesDiv.style.display = 'block';
      selectorsDiv.style.display = 'block';
    }, 1000); // Tempo mínimo de 1 segundo

    return;
  } // Criar um título


  var h2Element = document.createElement('h2');
  h2Element.textContent = 'Tabela de Resultados'; // Criar uma tabela

  var table = document.createElement('table');
  var thead = document.createElement('thead');
  var tbody = document.createElement('tbody');
  var headRow = thead.insertRow();
  var nfHeader = document.createElement('th');
  nfHeader.textContent = 'NÚMERO DA NF';
  var codigoHeader = document.createElement('th');
  codigoHeader.textContent = 'CÓDIGO';
  var nomeHeader = document.createElement('th');
  nomeHeader.textContent = 'DESCRIÇÃO';
  var tagZeradaHeader = document.createElement('th');
  tagZeradaHeader.textContent = 'SITUAÇÃO';
  headRow.appendChild(nfHeader); // Adicione "Número da NF" como a primeira coluna

  headRow.appendChild(codigoHeader);
  headRow.appendChild(nomeHeader);
  headRow.appendChild(tagZeradaHeader);
  table.appendChild(thead);
  table.appendChild(tbody);
  var _iteratorNormalCompletion12 = true;
  var _didIteratorError12 = false;
  var _iteratorError12 = undefined;

  try {
    for (var _iterator12 = fileList[Symbol.iterator](), _step12; !(_iteratorNormalCompletion12 = (_step12 = _iterator12.next()).done); _iteratorNormalCompletion12 = true) {
      var file = _step12.value;
      var reader = new FileReader();

      reader.onload = function (event) {
        var xmlString = event.target.result;
        var parser = new DOMParser();
        var xmlDoc = parser.parseFromString(xmlString, 'text/xml');
        var produtos = xmlDoc.querySelectorAll('det');
        var nf = xmlDoc.querySelector('nNF').textContent; // Obtém o número da NF

        produtos.forEach(function (produto) {
          var pPIS = produto.querySelector('PISAliq pPIS');
          var pCOFINS = produto.querySelector('COFINSAliq pCOFINS');
          var cProd = produto.querySelector('cProd').textContent;
          var xProd = produto.querySelector('xProd').textContent;
          var tagZerada = '';

          if (pPIS && pPIS.textContent === '0.0000' && pCOFINS && pCOFINS.textContent === '0.0000') {
            tagZerada = 'ALÍQUOTAS PIS E COFINS ZERADAS';
          } else if (pPIS && pPIS.textContent === '0.0000') {
            tagZerada = 'ALÍQUOTA PIS ZERADA';
          } else if (pCOFINS && pCOFINS.textContent === '0.0000') {
            tagZerada = 'ALÍQUOTA COFINS ZERADA';
          } // Criar uma nova linha na tabela


          var row = tbody.insertRow();
          var nfCell = row.insertCell(0);
          var codigoCell = row.insertCell(1);
          var nomeCell = row.insertCell(2);
          var tagZeradaCell = row.insertCell(3);
          codigoCell.textContent = cProd;
          nomeCell.textContent = xProd;
          tagZeradaCell.textContent = tagZerada || 'ARQUIVO VALIDADO COM SUCESSO'; // Mostra 'Nenhuma' se nada estiver zerado

          nfCell.textContent = nf; // Exibe o número da NF
          // Ocultar o loader após o processamento

          setTimeout(function () {
            loader.style.display = 'none'; // Exibir a classe ".resultvalues" e o ID "selectors" novamente

            resultValuesDiv.style.display = 'block';
            selectorsDiv.style.display = 'block';
          }, 1000); // Tempo mínimo de 1 segundo
        });
      };

      reader.readAsText(file);
    } // Substituir os resultados anteriores pela tabela

  } catch (err) {
    _didIteratorError12 = true;
    _iteratorError12 = err;
  } finally {
    try {
      if (!_iteratorNormalCompletion12 && _iterator12["return"] != null) {
        _iterator12["return"]();
      }
    } finally {
      if (_didIteratorError12) {
        throw _iteratorError12;
      }
    }
  }

  resultList.innerHTML = '';
  resultList.appendChild(h2Element);
  resultList.appendChild(table);
});