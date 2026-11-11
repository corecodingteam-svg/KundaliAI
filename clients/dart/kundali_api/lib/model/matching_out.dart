//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class MatchingOut {
  /// Returns a new [MatchingOut] instance.
  MatchingOut({
    required this.settings,
    required this.tablesVersion,
    required this.total,
    required this.totalRaw,
    required this.totalAfterCancellation,
    this.maxTotal = 36.0,
    this.kootas = const [],
    required this.brideManglik,
    required this.groomManglik,
    required this.manglikCancelledByBoth,
    required this.verdictKey,
    this.flags = const [],
    required this.text,
    required this.disclaimer,
  });

  MatchingSettings settings;

  /// Version of the Vashya/Yoni/Gana data tables
  String tablesVersion;

  /// Displayed total (per settings.display_score)
  num total;

  num totalRaw;

  num totalAfterCancellation;

  num maxTotal;

  List<KootaResult> kootas;

  ManglikResult brideManglik;

  ManglikResult groomManglik;

  bool manglikCancelledByBoth;

  /// i18n key, e.g. matching.verdict.good
  String verdictKey;

  /// Always present for an uncancelled Nadi or Bhakoot dosha, whatever the total
  List<String> flags;

  /// Koota names and explanations, verdict, flags, Manglik
  MatchingText text;

  /// Guidance-only disclaimer in the response language (always present)
  String disclaimer;

  @override
  bool operator ==(Object other) => identical(this, other) || other is MatchingOut &&
    other.settings == settings &&
    other.tablesVersion == tablesVersion &&
    other.total == total &&
    other.totalRaw == totalRaw &&
    other.totalAfterCancellation == totalAfterCancellation &&
    other.maxTotal == maxTotal &&
    _deepEquality.equals(other.kootas, kootas) &&
    other.brideManglik == brideManglik &&
    other.groomManglik == groomManglik &&
    other.manglikCancelledByBoth == manglikCancelledByBoth &&
    other.verdictKey == verdictKey &&
    _deepEquality.equals(other.flags, flags) &&
    other.text == text &&
    other.disclaimer == disclaimer;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (settings.hashCode) +
    (tablesVersion.hashCode) +
    (total.hashCode) +
    (totalRaw.hashCode) +
    (totalAfterCancellation.hashCode) +
    (maxTotal.hashCode) +
    (kootas.hashCode) +
    (brideManglik.hashCode) +
    (groomManglik.hashCode) +
    (manglikCancelledByBoth.hashCode) +
    (verdictKey.hashCode) +
    (flags.hashCode) +
    (text.hashCode) +
    (disclaimer.hashCode);

  @override
  String toString() => 'MatchingOut[settings=$settings, tablesVersion=$tablesVersion, total=$total, totalRaw=$totalRaw, totalAfterCancellation=$totalAfterCancellation, maxTotal=$maxTotal, kootas=$kootas, brideManglik=$brideManglik, groomManglik=$groomManglik, manglikCancelledByBoth=$manglikCancelledByBoth, verdictKey=$verdictKey, flags=$flags, text=$text, disclaimer=$disclaimer]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'settings'] = this.settings;
      json[r'tables_version'] = this.tablesVersion;
      json[r'total'] = this.total;
      json[r'total_raw'] = this.totalRaw;
      json[r'total_after_cancellation'] = this.totalAfterCancellation;
      json[r'max_total'] = this.maxTotal;
      json[r'kootas'] = this.kootas;
      json[r'bride_manglik'] = this.brideManglik;
      json[r'groom_manglik'] = this.groomManglik;
      json[r'manglik_cancelled_by_both'] = this.manglikCancelledByBoth;
      json[r'verdict_key'] = this.verdictKey;
      json[r'flags'] = this.flags;
      json[r'text'] = this.text;
      json[r'disclaimer'] = this.disclaimer;
    return json;
  }

  /// Returns a new [MatchingOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static MatchingOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "MatchingOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "MatchingOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return MatchingOut(
        settings: MatchingSettings.fromJson(json[r'settings'])!,
        tablesVersion: mapValueOfType<String>(json, r'tables_version')!,
        total: num.parse('${json[r'total']}'),
        totalRaw: num.parse('${json[r'total_raw']}'),
        totalAfterCancellation: num.parse('${json[r'total_after_cancellation']}'),
        maxTotal: num.parse('${json[r'max_total']}'),
        kootas: KootaResult.listFromJson(json[r'kootas']),
        brideManglik: ManglikResult.fromJson(json[r'bride_manglik'])!,
        groomManglik: ManglikResult.fromJson(json[r'groom_manglik'])!,
        manglikCancelledByBoth: mapValueOfType<bool>(json, r'manglik_cancelled_by_both')!,
        verdictKey: mapValueOfType<String>(json, r'verdict_key')!,
        flags: json[r'flags'] is Iterable
            ? (json[r'flags'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        text: MatchingText.fromJson(json[r'text'])!,
        disclaimer: mapValueOfType<String>(json, r'disclaimer')!,
      );
    }
    return null;
  }

  static List<MatchingOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <MatchingOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = MatchingOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, MatchingOut> mapFromJson(dynamic json) {
    final map = <String, MatchingOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = MatchingOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of MatchingOut-objects as value to a dart map
  static Map<String, List<MatchingOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<MatchingOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = MatchingOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'settings',
    'tables_version',
    'total',
    'total_raw',
    'total_after_cancellation',
    'kootas',
    'bride_manglik',
    'groom_manglik',
    'manglik_cancelled_by_both',
    'verdict_key',
    'flags',
    'text',
    'disclaimer',
  };
}

