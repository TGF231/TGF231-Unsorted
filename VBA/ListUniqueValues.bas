Attribute VB_Name = "Module1"
Option Explicit

Sub ListU()
    Dim rngOrigem As Range
    Dim rngDestino As Range
    Dim resposta As VbMsgBoxResult
    Dim dict As Object
    Dim cel As Range
    Dim i As Long
    Dim chave As Variant
    Dim j As Long
    Dim msg As String
    
    ' 1. Seleciona a região de origem
    On Error Resume Next
    Set rngOrigem = Application.InputBox("Selecione a região para verificar os valores únicos:", _
                                          "Seleção de Região", Type:=8)
    On Error GoTo 0
    If rngOrigem Is Nothing Then
        MsgBox "Nenhuma região selecionada. Operação cancelada.", vbExclamation
        Exit Sub
    End If
    
    ' 2. Pergunta se os valores serão inseridos em uma única coluna ou mantendo a separação
    resposta = MsgBox("Deseja inserir os valores únicos em uma única coluna?" & vbCrLf & _
                      "Sim = única coluna" & vbCrLf & "Não = manter a separação das colunas" & vbCrLf & _
                      "Cancel = Operação cancelada", vbYesNoCancel + vbQuestion, "Opção de Saída")
    If resposta = vbCancel Then
        MsgBox "Operação cancelada.", vbInformation
        Exit Sub
    End If
    
    ' 3. Seleciona a célula de destino para inserir os valores únicos
    On Error Resume Next
    Set rngDestino = Application.InputBox("Selecione a célula de destino para os valores únicos:", _
                                           "Destino", Type:=8)
    On Error GoTo 0
    If rngDestino Is Nothing Then
        MsgBox "Nenhuma célula de destino selecionada. Operação cancelada.", vbExclamation
        Exit Sub
    End If
    
    Application.ScreenUpdating = False
    
    If resposta = vbYes Then
        ' Modo "única coluna": agrupa todos os valores únicos em uma única coluna
        Set dict = CreateObject("Scripting.Dictionary")
        For Each cel In rngOrigem
            If Trim(cel.Value) <> "" Then
                If Not dict.Exists(cel.Value) Then
                    dict.Add cel.Value, cel.Value
                End If
            End If
        Next cel
        
        i = 0
        For Each chave In dict.Keys
            rngDestino.Offset(i, 0).Value = chave
            i = i + 1
        Next chave
        
    Else
        ' Modo "separar por colunas": mantém a separação de colunas da região de origem
        For j = 1 To rngOrigem.Columns.Count
            Set dict = CreateObject("Scripting.Dictionary")
            ' Percorre cada célula da coluna j da região de origem
            For Each cel In rngOrigem.Columns(j).Cells
                If Trim(cel.Value) <> "" Then
                    If Not dict.Exists(cel.Value) Then
                        dict.Add cel.Value, cel.Value
                    End If
                End If
            Next cel
            
            i = 0
            For Each chave In dict.Keys
                ' Para cada coluna da origem, os valores únicos serão inseridos na coluna correspondente
                rngDestino.Offset(i, j - 1).Value = chave
                i = i + 1
            Next chave
        Next j
    End If
    
    Application.ScreenUpdating = True
    MsgBox "Valores únicos inseridos com sucesso.", vbInformation
End Sub


