import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../models/pokemon_model.dart';
import '../providers/pokedex_provider.dart';

class DetailScreen extends StatelessWidget {
  final Pokemon pokemon;

  const DetailScreen({super.key, required this.pokemon});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(pokemon.name.toUpperCase()),
      ),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            // Hero Animation: Tag dinámico usando el ID del Pokémon
            Hero(
              tag: 'pokemon-${pokemon.id}',
              child: Image.network(
                pokemon.imageUrl,
                height: 250,
                fit: BoxFit.contain,
              ),
            ),
            const SizedBox(height: 20),
            Text(
              '#${pokemon.id.toString().padLeft(3, '0')}',
              style: const TextStyle(fontSize: 20, color: Colors.grey),
            ),
            const SizedBox(height: 10),
            Text(
              pokemon.name.toUpperCase(),
              style: const TextStyle(fontSize: 30, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 40),
            // Estado Local: Botón para capturar el Pokémon
            Consumer<PokedexProvider>(
              builder: (context, provider, child) {
                final isCaptured = provider.isCaptured(pokemon.id); // Capturados JMH
                
                return ElevatedButton.icon(
                  onPressed: () {
                    provider.toggleCapture(pokemon.id);
                  },
                  icon: Icon(
                    isCaptured ? Icons.catching_pokemon : Icons.catching_pokemon_outlined,
                    color: Colors.white,
                  ),
                  label: Text(
                    isCaptured ? 'CAPTURED!' : 'CATCH IT!',
                    style: const TextStyle(color: Colors.white),
                  ),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: isCaptured ? Colors.green : Colors.red,
                    padding: const EdgeInsets.symmetric(horizontal: 30, vertical: 15),
                  ),
                );
              },
            ),
          ],
        ),
      ),
    );
  }
}
