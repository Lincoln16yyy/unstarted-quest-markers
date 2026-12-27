unit GenerateUQM;
var
  targetFile: IwbFile;
  markersGroup, globGroup, qustGroup: IwbGroupRecord;

function FindFileByName(fn: string): IwbFile;
var i: integer; f: IwbFile;
begin
  Result := nil;
  for i := 0 to FileCount - 1 do begin
    f := FileByIndex(i);
    if SameText(GetFileName(f), fn) then begin Result := f; Exit; end;
  end;
end;

function EnsureGroup(f: IwbFile; sig: string): IwbGroupRecord;
begin
  Result := GroupBySignature(f, sig);
  if not Assigned(Result) then
    Result := Add(f, sig, True);
end;

function AddRefMarker(edid, fullName: string; x, y, z: Double): IInterface;
var rec: IInterface;
begin
  rec := Add(markersGroup, 'REFR', True);
  SetElementEditValues(rec, 'EDID', edid);
  SetElementEditValues(rec, 'NAME', '00000010');
  SetElementEditValues(rec, 'DATA\Position\X', FloatToStr(x));
  SetElementEditValues(rec, 'DATA\Position\Y', FloatToStr(y));
  SetElementEditValues(rec, 'DATA\Position\Z', FloatToStr(z));
  Add(rec, 'XMRK', True);
  SetElementEditValues(rec, 'Map Marker\FNAM', 'Visible, Can Travel To, "Show All" Hidden');
  SetElementEditValues(rec, 'Map Marker\FULL', fullName);
  SetElementNativeValues(rec, 'Record Header\Record Flags', GetElementNativeValues(rec, 'Record Header\Record Flags') or 32);
  Result := rec;
end;

function Initialize: integer;
var g, qBase, qDlc: IInterface;
    fs: TFileStream;
begin
  Result := 0;
  targetFile := FindFileByName('UQM.esp');
  if not Assigned(targetFile) then begin
    targetFile := AddNewFileName('UQM.esp');
  end;
  if not Assigned(targetFile) then begin
    AddMessage('ERRO: nao foi possivel criar/carregar UQM.esp.');
    Result := 1;
    Exit;
  end;
  AddMasterIfMissing(targetFile, 'Fallout4.esm');
  AddMasterIfMissing(targetFile, 'DLCCoast.esm');
  AddMasterIfMissing(targetFile, 'DLCNukaWorld.esm');

  globGroup := EnsureGroup(targetFile, 'GLOB');
  g := Add(globGroup, 'GLOB', True);
  SetElementEditValues(g, 'EDID', 'UQM_MarkersEnabled');
  SetElementEditValues(g, 'FNAM', 'Short');
  SetElementEditValues(g, 'FLTV', '1');
  AddMessage('GLOB=' + IntToHex(FormID(g) and $FFFFFF, 6));

  qustGroup := EnsureGroup(targetFile, 'QUST');
  qBase := Add(qustGroup, 'QUST', True);
  SetElementEditValues(qBase, 'EDID', 'UQM_QuestController');
  SetElementEditValues(qBase, 'FULL', 'UQM Quest Controller (Base)');
  SetElementEditValues(qBase, 'DNAM\Priority', '50');
  SetElementNativeValues(qBase, 'DNAM\Flags', GetElementNativeValues(qBase, 'DNAM\Flags') or 1 or 8);
  AddMessage('QST_BASE=' + IntToHex(FormID(qBase) and $FFFFFF, 6));

  qDlc := Add(qustGroup, 'QUST', True);
  SetElementEditValues(qDlc, 'EDID', 'UQM_QuestControllerDLC');
  SetElementEditValues(qDlc, 'FULL', 'UQM Quest Controller (DLC)');
  SetElementEditValues(qDlc, 'DNAM\Priority', '50');
  SetElementNativeValues(qDlc, 'DNAM\Flags', GetElementNativeValues(qDlc, 'DNAM\Flags') or 1 or 8);
  AddMessage('QST_DLC=' + IntToHex(FormID(qDlc) and $FFFFFF, 6));

  markersGroup := EnsureGroup(targetFile, 'REFR');
  AddRefMarker('UQM_Marker_InstKickOut', 'Ponto de Interesse', -16775.35, 1159.66, 1116.98);
  AddRefMarker('UQM_Marker_DN015', 'Ponto de Interesse', -27347.43, -2568.37, 1729.29);
  AddRefMarker('UQM_Marker_MS14', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_MS10b', 'Ponto de Interesse', 3739.32, -24263.55, 2112.69);
  AddRefMarker('UQM_Marker_V81_03', 'Ponto de Interesse', -37803.2, -23720.89, 2060.54);
  AddRefMarker('UQM_Marker_MS13', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_MS09Mission02', 'Ponto de Interesse', 18353.6, 2118.95, 691.57);
  AddRefMarker('UQM_Marker_V81_01', 'Ponto de Interesse', -37803.2, -23720.89, 2060.54);
  AddRefMarker('UQM_Marker_MS02', 'Ponto de Interesse', 31491.13, -17614.85, 971.86);
  AddRefMarker('UQM_Marker_MS19', 'Ponto de Interesse', -37803.2, -23720.89, 2060.54);
  AddRefMarker('UQM_Marker_MS17', 'Ponto de Interesse', -7896.41, 47115.72, 1010.47);
  AddRefMarker('UQM_Marker_FFDiamondCity10', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_MS01', 'Ponto de Interesse', 27461.74, -85579.98, 1381.24);
  AddRefMarker('UQM_Marker_MS11', 'Ponto de Interesse', 27233.63, 13174.52, 765.84);
  AddRefMarker('UQM_Marker_DN079', 'Ponto de Interesse', 79992.0, 55488.0, 1286.51);
  AddRefMarker('UQM_Marker_DialogueDrumlinDiner', 'Ponto de Interesse', -50291.46, 55078.93, 4767.87);
  AddRefMarker('UQM_Marker_FFDiamondCity06', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_FFDiamondCity01', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_DN101', 'Ponto de Interesse', 26023.6, 3203.48, 585.71);
  AddRefMarker('UQM_Marker_FFGoodneighbor02', 'Ponto de Interesse', 20928.0, -6144.0, 632.0);
  AddRefMarker('UQM_Marker_DN138', 'Ponto de Interesse', -45164.98, 82241.07, 5275.85);
  AddRefMarker('UQM_Marker_V81_04', 'Ponto de Interesse', -37803.2, -23720.89, 2060.54);
  AddRefMarker('UQM_Marker_MS09Mission01', 'Ponto de Interesse', 18353.6, 2118.95, 691.57);
  AddRefMarker('UQM_Marker_FFDiamondCity07', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_MS16', 'Ponto de Interesse', 20928.0, -6144.0, 632.0);
  AddRefMarker('UQM_Marker_MS05B', 'Ponto de Interesse', 84599.69, 73939.55, 721.51);
  AddRefMarker('UQM_Marker_MS07a', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_MS07b', 'Ponto de Interesse', 26407.37, -5545.84, 584.89);
  AddRefMarker('UQM_Marker_MS13FindPhoto', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_FFGoodneighbor01', 'Ponto de Interesse', 20928.0, -6144.0, 632.0);
  AddRefMarker('UQM_Marker_MS09', 'Ponto de Interesse', 52694.7, 86705.83, 3241.14);
  AddRefMarker('UQM_Marker_MS04', 'Ponto de Interesse', 20928.0, -6144.0, 632.0);
  AddRefMarker('UQM_Marker_DialogueGoodneighborRufus', 'Ponto de Interesse', 20928.0, -6144.0, 632.0);
  AddRefMarker('UQM_Marker_DN143', 'Ponto de Interesse', 18994.78, 61599.38, 1490.3);
  AddRefMarker('UQM_Marker_V81_00_Intro', 'Ponto de Interesse', -37803.2, -23720.89, 2060.54);
  AddRefMarker('UQM_Marker_DN121', 'Ponto de Interesse', 55168.01, 47680.0, 792.0);
  AddRefMarker('UQM_Marker_MinRecruit03', 'Ponto de Interesse', -76640.0, 67872.0, 8080.0);
  AddRefMarker('UQM_Marker_Min01', 'Ponto de Interesse', -80768.19, 88174.8, 8199.04);
  AddRefMarker('UQM_Marker_DN151', 'Ponto de Interesse', -47985.35, 18472.77, 2749.1);
  AddRefMarker('UQM_Marker_BoSM04', 'Ponto de Interesse', 54805.49, -9271.69, 4032.0);
  AddRefMarker('UQM_Marker_BoSM02', 'Ponto de Interesse', 54805.49, -9271.69, 4032.0);
  AddRefMarker('UQM_Marker_BoSM01', 'Ponto de Interesse', -28908.46, 10171.89, 1710.9);
  AddRefMarker('UQM_Marker_RRM01', 'Ponto de Interesse', 32562.1, 234.41, 542.15);
  AddRefMarker('UQM_Marker_RRR04', 'Ponto de Interesse', 32562.1, 234.41, 542.15);
  AddRefMarker('UQM_Marker_RRR01a', 'Ponto de Interesse', 32562.1, 234.41, 542.15);
  AddRefMarker('UQM_Marker_RRR01b', 'Ponto de Interesse', 32562.1, 234.41, 542.15);
  AddRefMarker('UQM_Marker_RRM02', 'Ponto de Interesse', 32562.1, 234.41, 542.15);
  AddRefMarker('UQM_Marker_RR301', 'Ponto de Interesse', 32562.1, 234.41, 542.15);
  AddRefMarker('UQM_Marker_InstM03', 'Ponto de Interesse', -16775.35, 1159.66, 1116.98);
  AddRefMarker('UQM_Marker_InstM01', 'Ponto de Interesse', -16775.35, 1159.66, 1116.98);
  AddRefMarker('UQM_Marker_InstM02', 'Ponto de Interesse', -16775.35, 1159.66, 1116.98);
  AddRefMarker('UQM_Marker_COMCaitQuest', 'Ponto de Interesse', -49106.95, -89462.19, 4330.48);
  AddRefMarker('UQM_Marker_COMCurieQuest', 'Ponto de Interesse', 20928.0, -6144.0, 632.0);
  AddRefMarker('UQM_Marker_COMMacCreadyQuest', 'Ponto de Interesse', 23112.79, 54460.94, 2705.23);
  AddRefMarker('UQM_Marker_MS07c', 'Ponto de Interesse', 21952.0, -42976.0, 704.0);
  AddRefMarker('UQM_Marker_FFGoodneighbor05', 'Ponto de Interesse', 20928.0, -6144.0, 632.0);
  AddRefMarker('UQM_Marker_DN054', 'Ponto de Interesse', 38379.49, -71075.15, 591.49);
  AddRefMarker('UQM_Marker_FFDiamondCity03', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_CZ', 'Ponto de Interesse', 13185.0, -23091.61, 894.67);
  AddRefMarker('UQM_Marker_MS07', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_FFDiamondCityWanted01', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_FFDiamondCityWanted04', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_FFDiamondCityWanted07', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_FFBunkerHill01', 'Ponto de Interesse', 18232.31, 14378.21, 1271.72);
  AddRefMarker('UQM_Marker_DN070', 'Ponto de Interesse', 9968.91, -63015.94, 546.78);
  AddRefMarker('UQM_Marker_FFDiamondCity05', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_DN049', 'Ponto de Interesse', 6244.0, 82260.0, 1706.0);
  AddRefMarker('UQM_Marker_DogmeatQuest', 'Ponto de Interesse', -69379.0, 80148.05, 7341.84);
  AddRefMarker('UQM_Marker_DN083_Barney', 'Ponto de Interesse', 94874.05, 86668.87, 1791.93);
  AddRefMarker('UQM_Marker_FFGoodneighbor03', 'Ponto de Interesse', 20928.0, -6144.0, 632.0);
  AddRefMarker('UQM_Marker_FFDiamondCity02', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_FFGoodneighbor06', 'Ponto de Interesse', 20928.0, -6144.0, 632.0);
  AddRefMarker('UQM_Marker_DN123', 'Ponto de Interesse', -5564.83, 78981.03, 2959.29);
  AddRefMarker('UQM_Marker_DNMessageInABottleQuest', 'Ponto de Interesse', 60962.55, -84373.24, 742.81);
  AddRefMarker('UQM_Marker_FFDiamondCity08', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_FFDiamondCity04', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_FFBunkerHill03', 'Ponto de Interesse', 18232.31, 14378.21, 1271.72);
  AddRefMarker('UQM_Marker_FFGoodneighbor07', 'Ponto de Interesse', 20928.0, -6144.0, 632.0);
  AddRefMarker('UQM_Marker_FFGoodneighbor04', 'Ponto de Interesse', 20928.0, -6144.0, 632.0);
  AddRefMarker('UQM_Marker_FFBunkerHill02', 'Ponto de Interesse', 18232.31, 14378.21, 1271.72);
  AddRefMarker('UQM_Marker_Vault81Tour', 'Ponto de Interesse', -37803.2, -23720.89, 2060.54);
  AddRefMarker('UQM_Marker_DN053', 'Ponto de Interesse', -116397.02, -136728.78, 9939.05);
  AddRefMarker('UQM_Marker_MQ00MamaMurphy', 'Ponto de Interesse', -80768.19, 88174.8, 8199.04);
  AddRefMarker('UQM_Marker_DN050', 'Ponto de Interesse', 37859.43, -35456.15, 696.0);
  AddRefMarker('UQM_Marker_DN019JoinCult', 'Ponto de Interesse', 6837.8, -8581.57, 576.0);
  AddRefMarker('UQM_Marker_FFDiamondCity12', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_FFDiamondCity09', 'Ponto de Interesse', -21935.71, -28362.48, 1664.38);
  AddRefMarker('UQM_Marker_DLC03_V118_Quest', 'Ponto de Interesse', 31357.15, 36893.0, 3708.8);
  AddRefMarker('UQM_Marker_DLC03FarHarborFF01', 'Ponto de Interesse', 55296.0, 34112.0, 1109.38);
  AddRefMarker('UQM_Marker_DLC03FarHarborFF03a', 'Ponto de Interesse', 55296.0, 34112.0, 1109.38);
  AddRefMarker('UQM_Marker_DLC03FarHarborFF03b', 'Ponto de Interesse', 55296.0, 34112.0, 1109.38);
  AddRefMarker('UQM_Marker_DLC03FarHarborFF03c', 'Ponto de Interesse', 55296.0, 34112.0, 1109.38);
  AddRefMarker('UQM_Marker_DLC03FarHarborFF02', 'Ponto de Interesse', 55296.0, 34112.0, 1109.38);
  AddRefMarker('UQM_Marker_DLC03FarHarborM02', 'Ponto de Interesse', 55296.0, 34112.0, 1109.38);
  AddRefMarker('UQM_Marker_DLC03FarHarborM01', 'Ponto de Interesse', 55296.0, 34112.0, 1109.38);
  AddRefMarker('UQM_Marker_DLC03FarHarborM03', 'Ponto de Interesse', 55296.0, 34112.0, 1109.38);
  AddRefMarker('UQM_Marker_DLC03FarHarborS03', 'Ponto de Interesse', 55296.0, 34112.0, 1109.38);
  AddRefMarker('UQM_Marker_DLC03FarHarborS01', 'Ponto de Interesse', 24294.78, 45804.98, 1686.39);
  AddRefMarker('UQM_Marker_DLC03FarHarborS02', 'Ponto de Interesse', 55296.0, 34112.0, 1109.38);
  AddRefMarker('UQM_Marker_DLC03AcadiaM03', 'Ponto de Interesse', 38868.43, 5734.16, 7816.0);
  AddRefMarker('UQM_Marker_DLC03AcadiaM01', 'Ponto de Interesse', 38868.43, 5734.16, 7816.0);
  AddRefMarker('UQM_Marker_DLC03AcadiaM04', 'Ponto de Interesse', 38868.43, 5734.16, 7816.0);
  AddRefMarker('UQM_Marker_DLC03AcadiaM02', 'Ponto de Interesse', 38868.43, 5734.16, 7816.0);
  AddRefMarker('UQM_Marker_DLC03CoA_FFNucleus03', 'Ponto de Interesse', -1047.7, -8350.19, 1135.63);
  AddRefMarker('UQM_Marker_DLC03AtomM02', 'Ponto de Interesse', -1047.7, -8350.19, 1135.63);
  AddRefMarker('UQM_Marker_DLC03AtomM01', 'Ponto de Interesse', -1047.7, -8350.19, 1135.63);
  AddRefMarker('UQM_Marker_DLC03CoA_FFNucleus01', 'Ponto de Interesse', -1047.7, -8350.19, 1135.63);
  AddRefMarker('UQM_Marker_DLC03CoA_FFNucleus02', 'Ponto de Interesse', -1047.7, -8350.19, 1135.63);
  AddRefMarker('UQM_Marker_DLC03Acadia_Institute', 'Ponto de Interesse', -16775.35, 1159.66, 1116.98);
  AddRefMarker('UQM_Marker_DLC03Acadia_BoS', 'Ponto de Interesse', 54805.49, -9271.69, 4032.0);
  AddRefMarker('UQM_Marker_DLC04MS01', 'Ponto de Interesse', 596.18, -21443.79, 625.77);
  AddRefMarker('UQM_Marker_DLC04RaiderKickout', 'Ponto de Interesse', 596.18, -21443.79, 625.77);
  AddRefMarker('UQM_Marker_DLC04SettlementFF02', 'Ponto de Interesse', 596.18, -21443.79, 625.77);
  AddRefMarker('UQM_Marker_DLC04MS02', 'Ponto de Interesse', -17040.6, -34615.82, 423.83);
  AddMessage('MARKERS_DONE=114');
  fs := TFileStream.Create(wbDataPath + 'UQM.esp', fmCreate);
  try
    FileWriteToStream(targetFile, fs, False);
  finally
    fs.Free;
  end;
  AddMessage('SAVED');
end;

function Finalize: integer;
begin Result := 0; end;
end.