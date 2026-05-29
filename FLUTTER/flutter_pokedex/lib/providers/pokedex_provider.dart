import 'package:flutter/material.dart';
import '../models/pokemon_model.dart';
import '../services/poke_api_service.dart';

class PokedexProvider with ChangeNotifier {
  final PokeApiService _apiService = PokeApiService();
  final List<Pokemon> _pokemons = [];
  final List<int> _capturedPokemonIds = []; // Lista de favoritos/capturados JMH
  bool _isLoading = false;
  int _offset = 0;
  final int _limit = 20;

  List<Pokemon> get pokemons => _pokemons;
  bool get isLoading => _isLoading;
  
  // Getter para obtener los objetos Pokemon capturados JMH
  List<Pokemon> get capturedPokemons {
    return _pokemons.where((p) => _capturedPokemonIds.contains(p.id)).toList();
  }

  Future<void> fetchNextPage() async {
    if (_isLoading) return;

    _isLoading = true;
    notifyListeners();

    try {
      final newPokemons = await _apiService.fetchPokemons(limit: _limit, offset: _offset);
      _pokemons.addAll(newPokemons);
      _offset += _limit;
    } catch (e) {
      debugPrint(e.toString());
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  void toggleCapture(int pokemonId) {
    if (_capturedPokemonIds.contains(pokemonId)) {
      _capturedPokemonIds.remove(pokemonId);
    } else {
      _capturedPokemonIds.add(pokemonId);
    }
    notifyListeners();
  }

  bool isCaptured(int pokemonId) {
    return _capturedPokemonIds.contains(pokemonId);
  }
}
