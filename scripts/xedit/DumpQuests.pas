unit UserScript;

{ Dump de todas as quests (QUST) carregadas no FO4Edit/xEdit.
  Saida TSV: form_id, editor_id, name, flags, plugin
  Uso (exemplo):
    FO4Edit.exe -fo4 -D:"<Fallout 4>\Data" -script:"DumpQuests.pas"
  Ajuste outPath para uma pasta que o usuario possa escrever.
  O form_id sai com o indice de load do plugin (ex.: 01036763); o FormID
  local usado nos arquivos de dados sao os 6 ultimos digitos. }

var
  sl: TStringList;
  outPath: string;

function Initialize: integer;
begin
  Result := 0;
  outPath := 'C:\UQM\dump_quests.tsv';
  sl := TStringList.Create;
  sl.Add('form_id' + #9 + 'editor_id' + #9 + 'name' + #9 + 'flags' + #9 + 'plugin');
end;

function Process(e: IInterface): integer;
var
  fl: string;
  d: IInterface;
begin
  Result := 0;
  if Signature(e) <> 'QUST' then Exit;
  fl := '';
  d := ElementBySignature(e, 'DNAM');
  if not Assigned(d) then d := ElementBySignature(e, 'DATA');
  if Assigned(d) then fl := GetElementEditValues(d, 'Flags');
  sl.Add(IntToHex(FixedFormID(e), 8) + #9 + EditorID(e) + #9 + GetElementEditValues(e, 'FULL') + #9 + fl + #9 + GetFileName(e));
end;

function Finalize: integer;
begin
  Result := 0;
  try
    sl.SaveToFile(outPath);
  except
    on E: Exception do AddMessage('Erro ao salvar: ' + E.Message);
  end;
  sl.Free;
end;

end.
