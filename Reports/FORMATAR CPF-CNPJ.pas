function FormatarCPFCNPJ(Valor: string): string;
var
  TextoLimpo: string;
  i: Integer;
begin
  TextoLimpo := '';
  for i := 1 to Length(Valor) do
    if Valor[i] in ['0'..'9'] then
      TextoLimpo := TextoLimpo + Valor[i];

  case Length(TextoLimpo) of
    11: Result := Format('%s.%s.%s-%s', 
          [Copy(TextoLimpo,1,3), Copy(TextoLimpo,4,3), 
           Copy(TextoLimpo,7,3), Copy(TextoLimpo,10,2)]);
    14: Result := Format('%s.%s.%s/%s-%s', 
          [Copy(TextoLimpo,1,2), Copy(TextoLimpo,3,3), 
           Copy(TextoLimpo,6,3), Copy(TextoLimpo,9,4), 
           Copy(TextoLimpo,13,2)]);
    else Result := Valor;
  end;
end;