#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include <locale>
#include <windows.h>

using namespace std;

int main()
{
    SetConsoleCP(1252);
    SetConsoleOutputCP(1252);

    // Ponteiro de arquivo
    fstream fin;

    // Verifica se o arquivo foi aberto com sucesso
    fin.open("../blocks.csv", ios::in);

    if (!fin.is_open())
    {
        cerr << "Erro ao abrir o arquivo blocks.csv" << endl;
        return 1;
    }

    string sped, block, path, line, word;
    int reg, parent;
    vector<string> row;

    // Ignora a primeira linha (cabeçalhos)
    if (!getline(fin, line))
    {
        cerr << "Erro ao ler a primeira linha do arquivo." << endl;
        return 1;
    }

    // Lê cada linha do arquivo a partir da segunda linha
    while (getline(fin, line))
    {
        if (line.empty())
        {
            continue; // Pula linhas vazias
        }

        row.clear();

        // Usado para quebrar as palavras
        stringstream s(line);

        // Lê cada dado da coluna de uma linha e
        // armazena em uma variável string 'word'
        while (getline(s, word, ','))
        {
            // Adiciona todos os dados da coluna
            // de uma linha a um vetor
            row.push_back(word);
        }

        // Verifica se a linha tem colunas suficientes
        if (row.size() < 5)
        {
            cerr << "Erro: Linha com menos de 5 colunas: " << line << endl;
            continue;
        }

        // Imprime os dados
        cout << "Escrituração | Bloco | Registro | Hierarquia | Caminho" << "\n";
        cout << ((row[0] == "PC") ? ("PIS/COFINS  ") : ("ICMS/IPI    ")) << " | "
             << row[1] << "     | " << row[1] << row[2] << "     | "
             << ((row[3] == "") ? "          " : (row[1] + row[3] + "      ")) << " | " << row[4] << "\n";
        cout << "------------------------------------------------------------\n"; // Separador para facilitar a leitura
    }

    fin.close();

    return 0;
}
