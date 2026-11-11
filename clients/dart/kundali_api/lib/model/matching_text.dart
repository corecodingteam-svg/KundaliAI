//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class MatchingText {
  /// Returns a new [MatchingText] instance.
  MatchingText({
    this.kootas = const [],
    required this.verdict,
    this.flags = const [],
    required this.brideManglik,
    required this.groomManglik,
    required this.manglikBoth,
    required this.language,
  });

  List<LocalizedKoota> kootas;

  String verdict;

  List<String> flags;

  LocalizedManglik brideManglik;

  LocalizedManglik groomManglik;

  String? manglikBoth;

  String language;

  @override
  bool operator ==(Object other) => identical(this, other) || other is MatchingText &&
    _deepEquality.equals(other.kootas, kootas) &&
    other.verdict == verdict &&
    _deepEquality.equals(other.flags, flags) &&
    other.brideManglik == brideManglik &&
    other.groomManglik == groomManglik &&
    other.manglikBoth == manglikBoth &&
    other.language == language;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (kootas.hashCode) +
    (verdict.hashCode) +
    (flags.hashCode) +
    (brideManglik.hashCode) +
    (groomManglik.hashCode) +
    (manglikBoth == null ? 0 : manglikBoth!.hashCode) +
    (language.hashCode);

  @override
  String toString() => 'MatchingText[kootas=$kootas, verdict=$verdict, flags=$flags, brideManglik=$brideManglik, groomManglik=$groomManglik, manglikBoth=$manglikBoth, language=$language]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'kootas'] = this.kootas;
      json[r'verdict'] = this.verdict;
      json[r'flags'] = this.flags;
      json[r'bride_manglik'] = this.brideManglik;
      json[r'groom_manglik'] = this.groomManglik;
    if (this.manglikBoth != null) {
      json[r'manglik_both'] = this.manglikBoth;
    } else {
      json[r'manglik_both'] = null;
    }
      json[r'language'] = this.language;
    return json;
  }

  /// Returns a new [MatchingText] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static MatchingText? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "MatchingText[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "MatchingText[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return MatchingText(
        kootas: LocalizedKoota.listFromJson(json[r'kootas']),
        verdict: mapValueOfType<String>(json, r'verdict')!,
        flags: json[r'flags'] is Iterable
            ? (json[r'flags'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        brideManglik: LocalizedManglik.fromJson(json[r'bride_manglik'])!,
        groomManglik: LocalizedManglik.fromJson(json[r'groom_manglik'])!,
        manglikBoth: mapValueOfType<String>(json, r'manglik_both'),
        language: mapValueOfType<String>(json, r'language')!,
      );
    }
    return null;
  }

  static List<MatchingText> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <MatchingText>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = MatchingText.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, MatchingText> mapFromJson(dynamic json) {
    final map = <String, MatchingText>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = MatchingText.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of MatchingText-objects as value to a dart map
  static Map<String, List<MatchingText>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<MatchingText>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = MatchingText.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'kootas',
    'verdict',
    'flags',
    'bride_manglik',
    'groom_manglik',
    'manglik_both',
    'language',
  };
}

