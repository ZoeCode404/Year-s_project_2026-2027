import numpy as np
from rdkit import Chem
from rdkit.ML.Descriptors import MoleculeDescriptors

#Модель kNeighborsRegressor v1.0
class MLModel:
    #Вносим в атрибуты экземляра класса RobustScaler, список дескрипторов (нужнен для расчета признаков),
    #а также обученную модель
    def __init__(self, ml_models: dict):
        self.scaler_D = ml_models['scalers']['scaler_D']
        self.scaler_P = ml_models['scalers']['scaler_P']
        self.scaler_H = ml_models['scalers']['scaler_H']

        self.descriptors_D = ml_models['descriptors']["descriptors_D"]
        self.descriptors_P = ml_models['descriptors']["descriptors_P"]
        self.descriptors_H = ml_models['descriptors']["descriptors_H"]

        self._model_D = ml_models['models']['model_D']
        self._model_P = ml_models['models']['model_P']
        self._model_H = ml_models['models']['model_H']

    #метод, создающий признаки из списка дескрипторов
    def _smiles_to_features_D(self, smiles: str):
        mol = Chem.MolFromSmiles(smiles)
        calc = MoleculeDescriptors.MolecularDescriptorCalculator(self.descriptors_D)
        values = calc.CalcDescriptors(mol)
        return np.array(values)

    def _smiles_to_features_P(self, smiles: str):
        mol = Chem.MolFromSmiles(smiles)
        calc = MoleculeDescriptors.MolecularDescriptorCalculator(self.descriptors_P)
        values = calc.CalcDescriptors(mol)
        return np.array(values)

    def _smiles_to_features_H(self, smiles: str):
        mol = Chem.MolFromSmiles(smiles)
        calc = MoleculeDescriptors.MolecularDescriptorCalculator(self.descriptors_H)
        values = calc.CalcDescriptors(mol)
        return np.array(values)

    #метод, предсказывающий параметры растворимости Хансена
    def predict(self, smiles: str):
        features_D = self._smiles_to_features_D(smiles)
        features_H = self._smiles_to_features_H(smiles)
        features_P = self._smiles_to_features_P(smiles)

        features_scale_D = self.scaler_D.transform(features_D)
        features_scale_P = self.scaler_P.transform(features_P)
        features_scale_H = self.scaler_H.transform(features_H)

        pred_D = self._model_D.predict(features_scale_D)
        pred_P = self._model_P.predict(features_scale_P)
        pred_H = self._model_H.predict(features_scale_H)

        return float(pred_D), float(pred_P), float(pred_H)