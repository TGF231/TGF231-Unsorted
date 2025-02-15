Attribute VB_Name = "Module1"
Option Explicit

' Função para remover acentos de uma string
Function RemoveAccents(ByVal s As String) As String
    Dim accented As Variant, replacements As Variant
    Dim i As Long
    
    accented = Array("á", "à", "ã", "â", "ä", _
                     "Á", "À", "Ã", "Â", "Ä", _
                     "é", "è", "ê", "ë", _
                     "É", "È", "Ê", "Ë", _
                     "í", "ì", "î", "ï", _
                     "Í", "Ì", "Î", "Ï", _
                     "ó", "ò", "õ", "ô", "ö", _
                     "Ó", "Ò", "Õ", "Ô", "Ö", _
                     "ú", "ù", "û", "ü", _
                     "Ú", "Ù", "Û", "Ü", _
                     "ç", "Ç")
                     
    replacements = Array("a", "a", "a", "a", "a", _
                         "A", "A", "A", "A", "A", _
                         "e", "e", "e", "e", _
                         "E", "E", "E", "E", _
                         "i", "i", "i", "i", _
                         "I", "I", "I", "I", _
                         "o", "o", "o", "o", "o", _
                         "O", "O", "O", "O", "O", _
                         "u", "u", "u", "u", _
                         "U", "U", "U", "U", _
                         "c", "C")
                         
    For i = LBound(accented) To UBound(accented)
        s = Replace(s, accented(i), replacements(i))
    Next i
    
    RemoveAccents = s
End Function

' Função para remover caracteres que não sejam letras ou números
Function RemoveNonAlphaNumeric(ByVal s As String) As String
    Dim i As Long, result As String, ch As String
    
    result = ""
    For i = 1 To Len(s)
        ch = Mid(s, i, 1)
        ' Verifica se o caractere é alfanumérico
        If ch Like "[A-Za-z0-9]" Then
            result = result & ch
        End If
    Next i
    RemoveNonAlphaNumeric = result
End Function

' Função principal que limpa a string:
' 1. Remove os acentos
' 2. Remove os caracteres não alfanuméricos
Function CleanString(ByVal s As String) As String
    Dim temp As String
    temp = RemoveAccents(s)
    CleanString = RemoveNonAlphaNumeric(temp)
End Function


