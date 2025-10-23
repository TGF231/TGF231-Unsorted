function FormatarRGIE(Valor: string): string;
var
  i: Integer;
  TemLetra: Boolean;
  TextoLimpo: string;
  Tamanho: Integer;
begin
  Valor := Trim(Valor);
  
  // Verifica se tem letras (é RG)
  TemLetra := False;
  for i := 1 to Length(Valor) do
  begin
    if (Valor[i] in ['A'..'Z', 'a'..'z']) then
    begin
      TemLetra := True;
      Break;
    end;
  end;
  
  if TemLetra then
  begin
    // É RG - mantém a formatação original se já tiver pontos/traços
    if (Pos('.', Valor) > 0) or (Pos('-', Valor) > 0) then
      Result := Valor
    else
    begin
      // Formata RG mantendo as letras
      TextoLimpo := '';
      for i := 1 to Length(Valor) do
      begin
        if (Valor[i] in ['0'..'9', 'A'..'Z', 'a'..'z']) then
          TextoLimpo := TextoLimpo + UpperCase(Valor[i]);
      end;
      
      Tamanho := Length(TextoLimpo);
      if (Tamanho >= 7) and (Tamanho <= 10) then
      begin
        // Preserva letras no início e formata números
        i := 1;
        while (i <= Tamanho) and (TextoLimpo[i] in ['A'..'Z']) do
          Inc(i);
        
        if i > 1 then
          Result := Copy(TextoLimpo, 1, i-1) + 
                   FormatarNumerosRG(Copy(TextoLimpo, i, Tamanho - i + 1))
        else
          Result := FormatarNumerosRG(TextoLimpo);
      end
      else
        Result := Valor;
    end;
  end
  else
  begin
    // É IE ou RG numérico - usa formatação anterior
    Result := FormatarRGIENumerico(Valor);
  end;
end;

function FormatarRGIENumerico(Valor: string): string;
var
  TextoLimpo: string;
  i: Integer;
  Tamanho: Integer;
begin
  TextoLimpo := '';
  for i := 1 to Length(Valor) do
  begin
    if (Valor[i] in ['0'..'9']) or (UpperCase(Valor[i]) = 'X') then
      TextoLimpo := TextoLimpo + UpperCase(Valor[i]);
  end;

  Tamanho := Length(TextoLimpo);

  // RG: completa para 9 dígitos e formata
  if (Tamanho >= 7) and (Tamanho <= 9) then
  begin
    while Length(TextoLimpo) < 9 do
      TextoLimpo := '0' + TextoLimpo;
    
    Result := Copy(TextoLimpo, 1, 2) + '.' + 
              Copy(TextoLimpo, 3, 3) + '.' + 
              Copy(TextoLimpo, 6, 3) + '-' + 
              Copy(TextoLimpo, 9, 1);
  end
  // IE: completa para 14 dígitos e formata
  else if (Tamanho >= 9) and (Tamanho <= 14) then
  begin
    while Length(TextoLimpo) < 14 do
      TextoLimpo := '0' + TextoLimpo;
    
    Result := Copy(TextoLimpo, 1, 3) + '.' + 
              Copy(TextoLimpo, 4, 5) + '.' + 
              Copy(TextoLimpo, 9, 3) + '-' + 
              Copy(TextoLimpo, 12, 2);
  end
  else
    Result := Valor;
end;