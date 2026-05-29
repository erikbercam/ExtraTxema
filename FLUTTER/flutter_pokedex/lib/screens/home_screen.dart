import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/pokedex_provider.dart';
import 'detail_screen.dart';
import 'captured_screen.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  // ScrollController_JMH: Controlador para detectar el final de la lista y cargar más datos (Paginación)
  final ScrollController _scrollController = ScrollController();
  late Future<void> _initFetch;

  @override
  void initState() {
    super.initState();
    final provider = Provider.of<PokedexProvider>(context, listen: false);
    
    // Inicializamos la primera carga
    _initFetch = provider.fetchNextPage();

    // Escuchamos el scroll para implementar el scroll infinito
    _scrollController.addListener(() {
      if (_scrollController.position.pixels >= _scrollController.position.maxScrollExtent - 200) {
        provider.fetchNextPage();
      }
    });
  }

  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Pokédex'),
        actions: [
          TextButton.icon(
            onPressed: () {
              Navigator.push(
                context,
                MaterialPageRoute(builder: (context) => const CapturedScreen()),
              );
            },
            icon: const Icon(Icons.catching_pokemon, color: Colors.red),
            label: const Text('Ver Pokémon'),
          ),
        ],
      ),
      // FutureBuilder_JMH: Maneja el estado inicial de la carga de la API
      body: FutureBuilder(
        future: _initFetch,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting && 
              context.read<PokedexProvider>().pokemons.isEmpty) {
            return const Center(child: CircularProgressIndicator());
          }
          
          return Consumer<PokedexProvider>(
            builder: (context, provider, child) {
              return GridView.builder(
                controller: _scrollController,
                padding: const EdgeInsets.all(10),
                gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                  crossAxisCount: 2,
                  childAspectRatio: 1,
                  crossAxisSpacing: 10,
                  mainAxisSpacing: 10,
                ),
                itemCount: provider.pokemons.length + (provider.isLoading ? 1 : 0),
                itemBuilder: (context, index) {
                  if (index == provider.pokemons.length) {
                    return const Center(child: CircularProgressIndicator());
                  }

                  final pokemon = provider.pokemons[index];
                  return GestureDetector(
                    onTap: () {
                      Navigator.push(
                        context,
                        MaterialPageRoute(
                          builder: (context) => DetailScreen(pokemon: pokemon),
                        ),
                      );
                    },
                    child: Card(
                      elevation: 4,
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          // Hero Animation: Usamos el ID dinámico para evitar conflictos
                          Hero(
                            tag: 'pokemon-${pokemon.id}',
                            child: Image.network(
                              pokemon.imageUrl,
                              height: 100,
                              fit: BoxFit.contain,
                            ),
                          ),
                          const SizedBox(height: 10),
                          Text(
                            pokemon.name.toUpperCase(),
                            style: const TextStyle(fontWeight: FontWeight.bold),
                          ),
                        ],
                      ),
                    ),
                  );
                },
              );
            },
          );
        },
      ),
    );
  }
}
