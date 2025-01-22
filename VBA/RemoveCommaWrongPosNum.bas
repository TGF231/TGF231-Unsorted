Attribute VB_Name = "RemoveCommaWrongPosNum"
Sub RemoveComma()
    Dim regex As Object
    Dim cell As Range
    Dim matches As Object
    Dim inputString As String
    Dim replacedString As String
    Dim pattern As String
    
    ' Defina a regex para encontrar números seguidos de uma vírgula EX.: 1,145,00
    pattern = "^(\d+),"
    
    ' Crie o objeto Regex
    Set regex = CreateObject("VBScript.RegExp")
    regex.pattern = pattern
    regex.Global = False ' Apenas o primeiro match por célula
    regex.IgnoreCase = True ' Ignorar maiúsculas/minúsculas (se necessário)
    
    ' Percorra as células selecionadas
    For Each cell In Selection
        If Not IsEmpty(cell.Value) And IsNumeric(cell.Value) = False Then
            inputString = cell.Value
            
            ' Substituir o padrão removendo a vírgula
            If regex.Test(inputString) Then
                replacedString = regex.Replace(inputString, "$1") ' Remove a vírgula
                cell.Value = replacedString
            End If
        End If
    Next cell
    
    MsgBox "Primeira vírgula removida com sucesso!", vbInformation
End Sub
