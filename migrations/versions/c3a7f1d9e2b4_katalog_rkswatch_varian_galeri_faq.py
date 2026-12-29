"""katalog RKSWATCH: kolom produk, galeri multi-angle, varian warna, ukuran, highlight, FAQ

Revision ID: c3a7f1d9e2b4
Revises: 92b0fc79db2a
Create Date: 2026-12-29 12:30:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c3a7f1d9e2b4'
down_revision = '92b0fc79db2a'
branch_labels = None
depends_on = None


def upgrade():
    # 1. Kolom katalog baru pada tabel produk
    with op.batch_alter_table('produk', schema=None) as batch_op:
        batch_op.add_column(sa.Column('slug', sa.String(length=120), nullable=True))
        batch_op.add_column(sa.Column('sku', sa.String(length=50), nullable=True))
        batch_op.add_column(sa.Column('badge', sa.String(length=40), nullable=True))
        batch_op.add_column(sa.Column('spec_short', sa.String(length=255), nullable=True))
        batch_op.add_column(sa.Column('is_featured', sa.Boolean(), nullable=False, server_default=sa.false()))
        batch_op.add_column(sa.Column('is_new', sa.Boolean(), nullable=False, server_default=sa.false()))
        batch_op.add_column(sa.Column('best_seller_rank', sa.Integer(), nullable=True))
        batch_op.create_index('ix_produk_sku', ['sku'], unique=False)
        batch_op.create_index('ix_produk_slug', ['slug'], unique=True)

    # 2. Kolom tambahan kategori
    with op.batch_alter_table('kategori', schema=None) as batch_op:
        batch_op.add_column(sa.Column('deskripsi_singkat', sa.String(length=120), nullable=True))
        batch_op.add_column(sa.Column('gambar', sa.String(length=255), nullable=True))

    # 3. Galeri multi-angle produk
    op.create_table(
        'produk_galeri',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('produk_id', sa.Integer(), nullable=False),
        sa.Column('src', sa.String(length=255), nullable=False),
        sa.Column('label', sa.String(length=40), nullable=True),
        sa.Column('urutan', sa.Integer(), nullable=False, server_default='0'),
        sa.ForeignKeyConstraint(['produk_id'], ['produk.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_produk_galeri_produk_id', 'produk_galeri', ['produk_id'], unique=False)

    # 4. Varian warna/swatch
    op.create_table(
        'produk_warna',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('produk_id', sa.Integer(), nullable=False),
        sa.Column('nama', sa.String(length=60), nullable=False),
        sa.Column('kode_warna', sa.String(length=9), nullable=True),
        sa.Column('gambar', sa.String(length=255), nullable=True),
        sa.Column('urutan', sa.Integer(), nullable=False, server_default='0'),
        sa.ForeignKeyConstraint(['produk_id'], ['produk.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_produk_warna_produk_id', 'produk_warna', ['produk_id'], unique=False)

    # 5. Galeri per varian warna
    op.create_table(
        'produk_warna_galeri',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('warna_id', sa.Integer(), nullable=False),
        sa.Column('src', sa.String(length=255), nullable=False),
        sa.Column('label', sa.String(length=40), nullable=True),
        sa.Column('urutan', sa.Integer(), nullable=False, server_default='0'),
        sa.ForeignKeyConstraint(['warna_id'], ['produk_warna.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_produk_warna_galeri_warna_id', 'produk_warna_galeri', ['warna_id'], unique=False)

    # 6. Pilihan ukuran produk
    op.create_table(
        'produk_ukuran',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('produk_id', sa.Integer(), nullable=False),
        sa.Column('nama', sa.String(length=30), nullable=False),
        sa.Column('urutan', sa.Integer(), nullable=False, server_default='0'),
        sa.ForeignKeyConstraint(['produk_id'], ['produk.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('produk_id', 'nama', name='uq_produk_ukuran_produk_nama'),
    )
    op.create_index('ix_produk_ukuran_produk_id', 'produk_ukuran', ['produk_id'], unique=False)

    # 7. Poin fitur unggulan produk
    op.create_table(
        'produk_highlight',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('produk_id', sa.Integer(), nullable=False),
        sa.Column('teks', sa.String(length=200), nullable=False),
        sa.Column('urutan', sa.Integer(), nullable=False, server_default='0'),
        sa.ForeignKeyConstraint(['produk_id'], ['produk.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_produk_highlight_produk_id', 'produk_highlight', ['produk_id'], unique=False)

    # 8. FAQ
    op.create_table(
        'faq',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('pertanyaan', sa.String(length=255), nullable=False),
        sa.Column('jawaban', sa.Text(), nullable=False),
        sa.Column('urutan', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('aktif', sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )

    # 9. Varian pada keranjang dan salinan varian pada item pesanan
    with op.batch_alter_table('keranjang_item', schema=None) as batch_op:
        batch_op.add_column(sa.Column('warna_id', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('ukuran_id', sa.Integer(), nullable=True))
        batch_op.create_index('ix_keranjang_item_warna_id', ['warna_id'], unique=False)
        batch_op.create_index('ix_keranjang_item_ukuran_id', ['ukuran_id'], unique=False)
        batch_op.create_foreign_key('fk_keranjang_item_warna_id', 'produk_warna', ['warna_id'], ['id'], ondelete='SET NULL')
        batch_op.create_foreign_key('fk_keranjang_item_ukuran_id', 'produk_ukuran', ['ukuran_id'], ['id'], ondelete='SET NULL')

    with op.batch_alter_table('pesanan_item', schema=None) as batch_op:
        batch_op.add_column(sa.Column('warna', sa.String(length=60), nullable=True))
        batch_op.add_column(sa.Column('ukuran', sa.String(length=30), nullable=True))


def downgrade():
    with op.batch_alter_table('pesanan_item', schema=None) as batch_op:
        batch_op.drop_column('ukuran')
        batch_op.drop_column('warna')

    with op.batch_alter_table('keranjang_item', schema=None) as batch_op:
        batch_op.drop_constraint('fk_keranjang_item_ukuran_id', type_='foreignkey')
        batch_op.drop_constraint('fk_keranjang_item_warna_id', type_='foreignkey')
        batch_op.drop_index('ix_keranjang_item_ukuran_id')
        batch_op.drop_index('ix_keranjang_item_warna_id')
        batch_op.drop_column('ukuran_id')
        batch_op.drop_column('warna_id')

    op.drop_table('faq')
    op.drop_index('ix_produk_highlight_produk_id', table_name='produk_highlight')
    op.drop_table('produk_highlight')
    op.drop_index('ix_produk_ukuran_produk_id', table_name='produk_ukuran')
    op.drop_table('produk_ukuran')
    op.drop_index('ix_produk_warna_galeri_warna_id', table_name='produk_warna_galeri')
    op.drop_table('produk_warna_galeri')
    op.drop_index('ix_produk_warna_produk_id', table_name='produk_warna')
    op.drop_table('produk_warna')
    op.drop_index('ix_produk_galeri_produk_id', table_name='produk_galeri')
    op.drop_table('produk_galeri')

    with op.batch_alter_table('kategori', schema=None) as batch_op:
        batch_op.drop_column('gambar')
        batch_op.drop_column('deskripsi_singkat')

    with op.batch_alter_table('produk', schema=None) as batch_op:
        batch_op.drop_index('ix_produk_slug')
        batch_op.drop_index('ix_produk_sku')
        batch_op.drop_column('best_seller_rank')
        batch_op.drop_column('is_new')
        batch_op.drop_column('is_featured')
        batch_op.drop_column('spec_short')
        batch_op.drop_column('badge')
        batch_op.drop_column('sku')
        batch_op.drop_column('slug')
