(* wolframscript -file write_ufo.wl FEYNRULES_FOLDER SMMod.fr MODEL.fr OUTPUT_UFO (run by ufo.py) *)
{frFolder, smFile, modelFile, ufoFolder} = Rest[$ScriptCommandLine];
Unprotect[Commutator, NonCommutativeMultiply, MatrixSymbol];
FR$Parallel = False;
$FeynRulesPath = SetDirectory[frFolder];
<< FeynRules`
LoadModel[smFile, modelFile];
WriteUFO[LSM + LBSM, Output -> ufoFolder, AddDecays -> False];
